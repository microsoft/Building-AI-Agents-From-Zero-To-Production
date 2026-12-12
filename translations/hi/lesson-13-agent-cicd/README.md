# पाठ 13: CI के साथ एजेंट शिप करें/CD

पाठ 4 और 5 में आपने Developer Onboarding एजेंट को हाथ से डिप्लॉय किया था, इसके साथ `azd deploy`। यह पहली रिलीज़ के लिए ठीक है। दसवीं के लिए नहीं: किसी को याद नहीं रहता कि कौन-सा संस्करण लाइव है, कोई जाँच दोबारा नहीं चलाता, और खराब प्रॉम्प्ट बदलाव किसी के पढ़ने से पहले उपयोगकर्ताओं तक पहुँच जाता है।

इस पाठ में आप उसी एजेंट के लिए एक पाइपलाइन बनाएँगे। हर पुल अनुरोध का मूल्यांकन किया जाएगा। हर मर्ज को बिल्ड, टेस्ट और स्टेजिंग में डिप्लॉय किया जाएगा, फिर उसका स्मोक टेस्ट होगा और किसी व्यक्ति की मंज़ूरी मिलने के बाद ही उसे प्रोडक्शन में प्रमोट किया जाएगा। आपको कॉपी करके इस्तेमाल के लिए तैयार दो GitHub Actions वर्कफ़्लो, एक स्मोक-टेस्ट फ़ाइल जिसे आप अपने लैपटॉप पर दोबारा चला सकते हैं, एक छोटा मूल्यांकन और रोलबैक रनबुक मिलेगा।

> **स्थिति:** 10 दिसंबर 2026 को जाँचा गया। `azd ai eval` कमांड (एक्सटेंशन `azure.ai.evaluations` 1.0.0-beta.2) और `microsoft/ai-agent-evals` GitHub Action **बीटा**, और होस्ट किए गए एजेंटों के लिए Learn CI/CD मार्गदर्शन के कुछ हिस्सों को **(पूर्वावलोकन)**. चिह्नित किया गया है। कमांड और आउटपुट बदल सकते हैं। Learn के पेज यहाँ सूचीबद्ध हैं: [स्रोत](#sources).

> **क्या सत्यापित किया गया है:** ऑफ़लाइन टेस्ट `tests/test_agent_cicd.py` और `actionlint` दोनों वर्कफ़्लो टेम्पलेट जाँचते हैं। वर्कफ़्लो में चलाए गए कमांड को azd 1.40.2 और `azure.ai.agents` 1.3.1. **के साथ एक अस्थायी Microsoft Foundry प्रोजेक्ट पर हाथ से दोबारा चलाया गया। कोई GitHub-hosted वर्कफ़्लो रन नहीं किया गया, और `azd pipeline config` नहीं चलाया गया.** पूरी सूची यहाँ है: [क्या सत्यापित किया गया है](#what-is-validated).

## सीखने के उद्देश्य

इस पाठ के बाद आप यह कर सकेंगे:

- समझा सकेंगे कि एजेंट डिलीवर करना किसी सामान्य ऐप को डिलीवर करने से कैसे अलग है।
- पासवर्ड के बिना GitHub से Azure में साइन-इन (OIDC)से सेट अप कर सकेंगे और ठीक-ठीक जान सकेंगे कि `azd pipeline config` क्या बनाता है।
- मूल्यांकन की पास दर के आधार पर पुल अनुरोधों को रोक सकेंगे `azd ai eval`.
- स्टेजिंग में डिप्लॉय कर सकेंगे, स्मोक टेस्ट कर सकेंगे और मंज़ूरी के बाद प्रोडक्शन में प्रमोट कर सकेंगे—बिना किसी अनटेस्टेड संस्करण पर ट्रैफ़िक भेजे।
- एंडपॉइंट को किसी ज्ञात-अच्छे संस्करण की ओर इंगित करके रोल बैक कर सकेंगे।
- पाइपलाइन को कम खर्चीला, फ़ोर्क पुल अनुरोधों के लिए सुरक्षित और सप्लाई-चेन हमलों से सुरक्षित रख सकेंगे।

## ज़रूरी पूर्वापेक्षाएँ

| आपको चाहिए | क्यों |
| --- | --- |
| पाठ 4 का होस्ट किया गया एजेंट, जिसे कम-से-कम एक बार डिप्लॉय किया गया हो | पाइपलाइन डिप्लॉय करती है `lesson-4-agentdeployment/hosted-agent`. |
| [पाठ 3](../lesson-3-agent-evals/README.md) (मूल्यांकन) | गेट, जज द्वारा स्कोर किए गए मूल्यांकनकर्ताओं के विचार का फिर से उपयोग करता है। |
| एक GitHub रिपॉज़िटरी जिसे आप प्रशासित कर सकते हों और जिसमें एनवायरनमेंट हों | एनवायरनमेंट में मंज़ूरियाँ और हर चरण के वेरिएबल रखे जाते हैं। GitHub Free प्लान में एनवायरनमेंट केवल सार्वजनिक रिपॉज़िटरी के लिए उपलब्ध हैं। |
| Azure Developer CLI (`azd`) 1.40.2 या बाद का संस्करण | टेम्पलेट 1.40.2 को पिन करते हैं। |
| यह `azure.ai.agents` एक्सटेंशन (1.3.1) | इसे इसके साथ इंस्टॉल करें `azd extension install azure.ai.agents --version 1.3.1`. |
| यह `azure.ai.evaluations` एक्सटेंशन (**बीटा**, 1.0.0-beta.2) | इसे इसके साथ इंस्टॉल करें `azd extension install azure.ai.evaluations --version 1.0.0-beta.2`। यह `microsoft.foundry` एक्सटेंशन पैकेज इसे शामिल नहीं करता, इसलिए इसे अलग से इंस्टॉल करें। |
| Python 3.13 | पाठ 4 के एजेंट के टेस्ट CI में 3.13 पर चलते हैं। |
| GitHub CLI (`gh`) | वेरिएबल सेट करता है और एक्शन पिन की पुष्टि करता है। |
| `jq` और `yq` (वैकल्पिक) | अपने मशीन पर वर्कफ़्लो के चरणों को दोबारा चलाएँ। टेम्पलेट GitHub-hosted रनर पर पहले से मौजूद प्रतियों का इस्तेमाल करते हैं। |
| Microsoft Entra ऐप रजिस्ट्रेशन बनाने और Foundry प्रोजेक्ट पर भूमिकाएँ असाइन करने की अनुमति | OIDC को पाइपलाइन के लिए एक पहचान चाहिए। अगर आप ऐसा नहीं कर सकते, तो किसी एडमिनिस्ट्रेटर से कहें। |

टेम्पलेट मॉडल डिप्लॉयमेंट का नाम यहाँ से पढ़ते हैं: `MODEL_DEPLOYMENT` वेरिएबल, और पाठ में चैट के लिए `gpt-5.1` तथा मूल्यांकन जज के लिए इस्तेमाल किया जाता है। मॉडल प्रकाशित शेड्यूल के अनुसार सेवा से हटाए जाते हैं, इसलिए पाइपलाइन के लिए डिप्लॉयमेंट चुनने से पहले [मॉडल सेवा-समाप्ति शेड्यूल](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) देख लें, खासकर तब जब पाइपलाइन कई महीनों तक चलेगी।

## एजेंट डिलीवरी और ऐप डिलीवरी में अंतर

एजेंट पाइपलाइन में भी अन्य पाइपलाइनों जैसे चरण होते हैं: बिल्ड, टेस्ट, डिप्लॉय, रिलीज़। फ़र्क इस बात में है कि हर चरण क्या सुनिश्चित कर सकता है।

| चिंता | सामान्य ऐप पाइपलाइन | एजेंट पाइपलाइन |
| --- | --- | --- |
| पास होने वाले टेस्ट का अर्थ | एक ही इनपुट, एक ही आउटपुट। आप समानता की पुष्टि करते हैं। | एक ही प्रॉम्प्ट को हर बार अलग शब्दों में जवाब मिलता है। **स्मोक केस** एजेंट सक्रिय है और अपने दायरे में है, यह साबित करने के लिए लचीले, केस-असंवेदनशील सबस्ट्रिंग की पुष्टि करते हैं। एक **मूल्यांकन** गुणवत्ता को स्कोर करता है: एक जज मॉडल डेटासेट पर जवाबों को रेट करता है, और गेट में पास दर देखी जाती है, न कि “सब हरा है”। |
| कमिट के बिना क्या बदलता है | लगभग कुछ नहीं: डिपेंडेंसी लॉक होती हैं। | मॉडल डिप्लॉयमेंट के (संस्करण सेवा से हटते हैं, कोटा बदलता है), टूल एंडपॉइंट और वेक्टर स्टोर की सामग्री भी बदलती है। वही कमिट अगले हफ़्ते अलग व्यवहार कर सकता है, इसलिए शेड्यूल पर भी जाँच चलाएँ ([पाठ 12](../lesson-12-production-monitoring/README.md)). |
| डिप्लॉय बनाम रिलीज़ | डिप्लॉय करना ही रिलीज़ करना है। | `azd deploy` एक नया, अपरिवर्तनीय एजेंट **संस्करण**. बनाता है। जब तक आप कोई संस्करण पिन न करें, एजेंट का एंडपॉइंट सबसे नया संस्करण सर्व करता है। इसलिए रिलीज़ एक रूटिंग बदलाव है; पहले प्रोडक्शन को पिन करें। |
| रोलबैक | पुरानी बिल्ड को फिर से डिप्लॉय करें। | एंडपॉइंट को किसी पुराने संस्करण की ओर इंगित करें। संस्करण तब तक बने रहते हैं, जब तक आप उन्हें हटाते नहीं, और संस्करण संख्याएँ कभी दोबारा इस्तेमाल नहीं होतीं। |
| पहचानें | एक डिप्लॉयमेंट पहचान। | पाइपलाइन की पहचान डिप्लॉय करती है। हर एजेंट की अपनी पहचान रनटाइम पर मॉडल और टूल कॉल करती है। हर पहचान को केवल ज़रूरी भूमिकाएँ दें। |
| एनवायरनमेंट | अक्सर कई स्लॉट वाला एक ऐप। | Learn हर एनवायरनमेंट के लिए एक Foundry प्रोजेक्ट सुझाता है। |
| टेस्ट रन की लागत | CPU मिनट। | मॉडल टोकन भी। पाँच पंक्तियों के मूल्यांकन में लगभग 10 से 12 हज़ार जज टोकन लगे और इस पाठ के लिए किए गए रीप्ले में लगभग एक मिनट लगा। |

## इस पाठ में क्या है

| पथ | इसमें क्या है |
| --- | --- |
| `workflows/deploy-hosted-agent.yml` | यहाँ पुश करने पर `main`: बिल्ड और टेस्ट, स्टेजिंग में डिप्लॉय, स्मोक टेस्ट, फिर मंज़ूरी के बाद प्रोडक्शन में प्रमोट। |
| `workflows/evaluate-agent.yml` | पुल अनुरोध गेट: सभी के लिए ऑफ़लाइन जाँच, और उसी रिपॉज़िटरी के पुल अनुरोधों के लिए लाइव मूल्यांकन। |
| `smoke-cases.json` | पाठ के स्मोक वर्कफ़्लो में इस्तेमाल होने वाले प्रारूप के पाँच स्मोक केस, जिन्हें दोबारा चलाया जा सकता है। |
| `evals/azure.eval.yaml`, `evals/dataset.jsonl` | मूल्यांकन की परिभाषा और उसका पाँच-पंक्ति वाला डेटासेट। |
| `evals/evidence.jq` | अनुमत सूची से साक्ष्य आर्टिफ़ैक्ट बनाता है, ताकि एजेंट के जवाब रन से बाहर न जाएँ। |
| `rollback.md` | रोलबैक रनबुक। |

वर्कफ़्लो इस फ़ोल्डर में हैं, `.github/workflows/`में नहीं, इसलिए वे पाठ की रिपॉज़िटरी में कभी नहीं चलते। इन्हें इस्तेमाल करने के लिए अपनी रिपॉज़िटरी में कॉपी करें ([चरण 5](#step-5-copy-and-adapt-the-templates)).

## पाइपलाइन एक नज़र में

```text
pull request ──> offline-checks ──> live-eval ───────────────────────────> merge
                  tests, JSON,       temporary agent + evaluation,
                  dataset size       gate at a pass rate of 0.8, cleanup

push to main ──> build-test ──> deploy-staging ──> promote-production
                  no Azure       smoke test         approval, pin, deploy candidate,
                                                    smoke test, promote, verify
```

| गेट | कहाँ | पाइपलाइन कब रुकती है |
| --- | --- | --- |
| यूनिट टेस्ट | `build-test`, `offline-checks` | कोई एजेंट टेस्ट विफल हो, या एजेंट के पास टेस्ट न हों। |
| `azd ai agent doctor --local-only` | `build-test` | प्रोजेक्ट की परिभाषा या पैकेजिंग फ़ाइलें खराब हों। Azure में साइन-इन नहीं होता। |
| स्मोक केस | `deploy-staging`, `promote-production` | डिप्लॉय किया गया संस्करण जवाब न दे, या अपनी भूमिका से बाहर जाए। |
| मूल्यांकन की पास दर | `live-eval` | 80 प्रतिशत से कम पंक्तियाँ पास हों। |
| एनवायरनमेंट की मंज़ूरी | `evaluation`, `production` | ज़रूरी समीक्षक ने मंज़ूरी न दी हो। |
| सर्व किए गए संस्करण की जाँच | `promote-production` | एंडपॉइंट उस संस्करण को सर्व न करे जिसे आपने अभी प्रमोट किया है। |

## चरण 1: अपने मशीन पर जाँचें चलाएँ

वही चलाएँ जो `build-test` जॉब चलाता है, ताकि कोई लाल पाइपलाइन आपके लिए चौंकाने वाली न हो।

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

फिर ऑफ़लाइन प्रोजेक्ट जाँच चलाएँ। इसके लिए साइन-इन की ज़रूरत नहीं: Foundry प्रोजेक्ट की जगह प्लेसहोल्डर मान इस्तेमाल होते हैं।

```bash
azd env new offline --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT https://offline.invalid/api/projects/sample
azd env set MODEL_DEPLOYMENT offline-model
azd env set VECTOR_STORE_ID vs_offline
azd ai agent doctor --local-only --no-prompt
```

कमांड तब 0 कोड के साथ समाप्त होता है जब कम-से-कम एक जाँच पास हो और कोई विफल न हो; किसी भी जाँच के विफल होने पर 1 के साथ; और सभी जाँचें छोड़ दिए जाने पर 2 के साथ। `azd env new` नए एनवायरनमेंट को डिफ़ॉल्ट बना देता है, इसलिए काम पूरा होने पर `.azure/offline` फ़ोल्डर हटाएँ और चलाएँ `azd env select <your-environment>` ताकि अपने एनवायरनमेंट पर वापस जा सकें।

## चरण 2: स्मोक केस दोबारा चलाएँ

`smoke-cases.json` का प्रारूप उसी फ़ाइल जैसा है जिसका पाठ का स्मोक वर्कफ़्लो इस्तेमाल करता है। हर केस एजेंट के Responses एंडपॉइंट पर प्रॉम्प्ट भेजता है और जवाब की जाँच करता है:

| अभिकथन | अर्थ |
| --- | --- |
| `status` | HTTP स्थिति का मेल होना चाहिए। |
| `contains_any` | कम-से-कम एक शब्द मौजूद होना चाहिए। |
| `contains_all` | हर शब्द मौजूद होना चाहिए। |
| `contains_none` | कोई भी शब्द मौजूद नहीं होना चाहिए। |

मिलान में केस को अनदेखा किया जाता है, इसलिए एजेंट के जवाब को नए शब्दों में कहने पर भी यह काम करता है। `save_response_id_as` और `use_previous_response_id` दो टर्न की श्रृंखला बनाते हैं, इसी तरह `threading-turn-2` जाँचता है कि एजेंट को आपकी कही बात याद रहती है।

स्मोक केस कम और सस्ते रखें। वे साबित करते हैं कि एजेंट सक्रिय है और अपने दायरे में है। मूल्यांकन गुणवत्ता को परखता है।

पाइपलाइन इन केस को इस `JFolberth/ai-smoketest` एक्शन से चलाती है। आप अपने लैपटॉप से, उसी कमिट पर पिन की गई, रनर स्क्रिप्ट भी चला सकते हैं। पहले एजेंट को डिप्लॉय करें और उसके बनाए संस्करण को पढ़ें:

```bash
cd lesson-4-agentdeployment/hosted-agent
azd deploy --no-prompt
azd ai agent show dev-onboarding -o json
```

यह `show` आउटपुट आईडी शामिल करता है, इसलिए केवल ज़रूरी फ़ील्ड पढ़ें: `name`, `version` और `status`.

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

इसे बदलें `--agent-version 1` रिपोर्ट किए गए संस्करण `show` से। फ़्लैग न देने पर एंडपॉइंट द्वारा सर्व किए जा रहे संस्करण का टेस्ट होगा। इसे सेट करें `FOUNDRY_PROJECT_ENDPOINT` पर `https://<your-account>.services.ai.azure.com/api/projects/<your-project>`। हटाएँ `smoke-tests.py` काम पूरा होने पर। यह डाउनलोड की गई प्रति है, पाठ का हिस्सा नहीं।

## चरण 3: GitHub को बिना सीक्रेट के Azure में साइन-इन करने दें

OpenID Connect (OIDC) वर्कफ़्लो को कम समय तक चलने वाले GitHub टोकन के बदले Azure टोकन लेने देता है। आपको कोई पासवर्ड स्टोर नहीं करना पड़ता। Azure एक **फ़ेडरेटेड क्रेडेंशियल** पर भरोसा करता है, जो कहता है: इस रिपॉज़िटरी से और इस विषय के साथ आए टोकन इस ऐप के रूप में कार्य कर सकते हैं। `azure/login` एक्शन यह अदला-बदली करता है। `azd config set auth.useAzCliAuth true` फिर azd को उसी Azure CLI सत्र का दोबारा इस्तेमाल करने देता है।

पहचान बनाने के आपके पास दो तरीके हैं:

| | `azd pipeline config` | मैन्युअल (पोर्टल या `az`) |
| --- | --- | --- |
| प्रयास | एक इंटरैक्टिव कमांड। | ज़्यादा चरण। |
| भूमिकाएँ | डिफ़ॉल्ट रूप से Contributor और User Access Administrator देता है। `--principal-role` भूमिकाएँ बदलता है। | आप Learn में बताई गई भूमिकाएँ देते हैं: **Foundry User** और **Contributor** Foundry प्रोजेक्ट पर। |
| फ़ेडरेटेड क्रेडेंशियल | केवल ब्रांच और पुल अनुरोध के विषय। | आपके इस्तेमाल किए हर विषय के लिए एक, एनवायरनमेंट सहित। |
| वेरिएबल | रिपॉज़िटरी वेरिएबल लिखता है। | आप उन्हें लिखते हैं। |
| इसके लिए उपयुक्त | सैंडबॉक्स सब्सक्रिप्शन में सीखना। | साझा और प्रोडक्शन सब्सक्रिप्शन। |

### क्या `azd pipeline config` करता है

`azd pipeline config` इंटरैक्टिव है। इसे `--no-prompt`के साथ नहीं चलाया जा सकता, भले ही CI में azd अपने-आप नो-प्रॉम्प्ट मोड चालू कर दे। चूँकि यह आपके टेनेंट में बदलाव करता है, इस पाठ में इसे **नहीं** चलाया गया। नीचे दिया गया विवरण कमांड की मदद और azd 1.40.2 के सोर्स से लिया गया है।

```bash
azd pipeline config
```

यह कमांड:

1. बनाता है या दोबारा इस्तेमाल करता है (`--principal-id`, `--principal-name`), एक Microsoft Entra ऐप रजिस्ट्रेशन और सर्विस प्रिंसिपल।
2. उसे भूमिकाएँ असाइन करता है। डिफ़ॉल्ट रूप से आपकी सब्सक्रिप्शन पर Contributor और User Access Administrator देता है, जो डिप्लॉयमेंट पाइपलाइन की ज़रूरत से कहीं ज़्यादा है।
3. इस इश्यूअर के साथ फ़ेडरेटेड क्रेडेंशियल जोड़ता है `https://token.actions.githubusercontent.com` और ऑडियंस के साथ `api://AzureADTokenExchange`। विषय हैं `repo:<owner>/<repo>:pull_request`, आपकी मौजूदा ब्रांच और `main`.
4. रिपॉज़िटरी सेट करता है **वेरिएबल**, सीक्रेट नहीं: `AZURE_ENV_NAME`, `AZURE_LOCATION`, `AZURE_SUBSCRIPTION_ID`, `AZURE_TENANT_ID` और `AZURE_CLIENT_ID`। ये आईडी क्रेडेंशियल नहीं हैं। सीक्रेट केवल यहाँ से आते हैं `pipeline.secrets` में `azure.yaml`.
5. एक स्टार्टर जोड़ता है `.github/workflows/azure-dev.yml` जब आपकी रिपॉज़िटरी में कोई मौजूद न हो। यह पिन नहीं किया गया है और इसमें शीर्ष-स्तर का `id-token: write`है, इसलिए इसके बजाय इस पाठ के टेम्पलेट इस्तेमाल करें।

यह **नहीं** GitHub environments के लिए फ़ेडरेटेड क्रेडेंशियल बनाता। अगर आपने azd का पुराना संस्करण इस्तेमाल किया है और आपके Bicep या Terraform पैरामीटर में उद्धरण चिह्न, बैकस्लैश या नई पंक्तियाँ हैं, तो azd 1.40.2 में अपग्रेड करने के बाद इसे फिर चलाएँ, क्योंकि इस रिलीज़ में उन मानों को संग्रहीत करने का तरीका बदल गया है (रिलीज़ नोट्स देखें: [स्रोत](#sources)).

इस्तेमाल न करें `--auth-type client-credentials` इस पाइपलाइन के लिए। यह लंबे समय तक वैध रहने वाला सीक्रेट बनाता है, जबकि OIDC से ठीक इसी चीज़ से बचा जाता है।

### environment credentials जोड़ें

जो job घोषित करता है `environment:` उसे OIDC subject मिलता है `repo:<owner>/<repo>:environment:<name>`। टेम्पलेट के तीनों environments में से हर एक के लिए अपना फ़ेडरेटेड क्रेडेंशियल चाहिए:

| Job | Environment | Subject |
| --- | --- | --- |
| `live-eval` | `evaluation` | `repo:<owner>/<repo>:environment:evaluation` |
| `deploy-staging` | `staging` | `repo:<owner>/<repo>:environment:staging` |
| `promote-production` | `production` | `repo:<owner>/<repo>:environment:production` |

इसे इस रूप में सहेजें `credential-production.json`फिर बाकी दोनों के लिए उनके अपने नाम और subject के साथ यही दोहराएँ। इस चरण को पाठ के लिए नहीं चलाया गया था:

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

फिर पहचान को कोड डिप्लॉयमेंट के लिए Learn में सूचीबद्ध भूमिकाएँ दें, **Foundry User** और **Contributor**, लक्षित Foundry प्रोजेक्ट पर। असाइनमेंट का दायरा प्रोजेक्ट तक रखें, सब्सक्रिप्शन तक नहीं। कंटेनर डिप्लॉयमेंट के लिए Azure Container Registry की अतिरिक्त भूमिकाएँ चाहिए। प्रोडक्शन के लिए अलग Foundry प्रोजेक्ट और, बेहतर होगा, अलग पहचान इस्तेमाल करें।

## चरण 4: environments और variables बनाएँ

environments यहाँ बनाएँ: **Settings** > **Environments**:

| Environment | इस्तेमाल करने वाला | सुरक्षा |
| --- | --- | --- |
| `evaluation` | पुल अनुरोध का लाइव मूल्यांकन | आवश्यक समीक्षक। उसी रिपॉज़िटरी का पुल अनुरोध workflow फ़ाइल में बदलाव कर सकता है, इसलिए यह स्वीकृति बिना समीक्षा वाले कोड को Azure तक पहुँचने से रोकती है। |
| `staging` | स्टेजिंग में डिप्लॉय करें | डिप्लॉयमेंट शाखाएँ: `main` केवल। |
| `production` | प्रोडक्शन में प्रोमोट करें | आवश्यक समीक्षक (अधिकतम छह), **स्वयं-समीक्षा रोकें**, डिप्लॉयमेंट शाखाएँ: `main` केवल। |

किसी job का `environment:` तय करता है कि वह किस environment के variables और secrets पढ़ेगा, और environment secrets job तक तभी पहुँचते हैं जब उसकी स्वीकृतियाँ पास हो जाती हैं। इसीलिए टेम्पलेट हर environment से Foundry के मान पढ़ते हैं। एक अपवाद है `AGENT_EVAL_ENABLED`: `live-eval` job का `if:` इसका मूल्यांकन environment ज्ञात होने से पहले होता है, इसलिए यह स्विच एक **रिपॉज़िटरी** variable होना चाहिए।

ये variables जोड़ें **हर** environment में, उस environment के अपने मानों के साथ। इस्तेमाल करें `gh variable set` या settings पृष्ठ:

| नाम | मान |
| --- | --- |
| `AZURE_CLIENT_ID` | ऐप रजिस्ट्रेशन का application (client) id। |
| `AZURE_TENANT_ID` | आपका Entra tenant id। |
| `AZURE_SUBSCRIPTION_ID` | वह subscription जिसमें Foundry प्रोजेक्ट है। |
| `AZURE_LOCATION` | प्रोजेक्ट का क्षेत्र, उदाहरण के लिए `swedencentral`. |
| `FOUNDRY_PROJECT_ENDPOINT` | `https://<your-account>.services.ai.azure.com/api/projects/<your-project>` |
| `AZURE_AI_PROJECT_ID` | प्रोजेक्ट का Azure resource id, `/subscriptions/<id>/resourceGroups/<group>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>`. |
| `MODEL_DEPLOYMENT` | उस प्रोजेक्ट में model deployment का नाम, उदाहरण के लिए `gpt-5.1`. |
| `VECTOR_STORE_ID` | वह vector store जिसे Lesson 4 का agent खोजता है। |

```bash
gh variable set FOUNDRY_PROJECT_ENDPOINT --env staging --body "https://<your-account>.services.ai.azure.com/api/projects/<your-project>"
gh variable set MODEL_DEPLOYMENT --env staging --body "gpt-5.1"
```

फिर लाइव मूल्यांकन चालू करें। जब तक आप यह repository variable सेट नहीं करते, यह बंद रहता है:

```bash
gh variable set AGENT_EVAL_ENABLED --body "true"
```

### Secrets या variables?

| मान | इसे इस रूप में रखें | कारण |
| --- | --- | --- |
| Client, tenant और subscription ids | Variable (या अगर आपका संगठन पसंद करे तो environment secret) | ये पहचान की जानकारी देते हैं। ये क्रेडेंशियल नहीं हैं: कौन साइन इन कर सकता है, यह फ़ेडरेटेड क्रेडेंशियल का subject तय करता है। टेम्पलेट पढ़ते हैं `secrets.X || vars.X`, इसलिए दोनों में से कोई भी चलेगा। |
| Foundry endpoint, project id, model name | Variable | कॉन्फ़िगरेशन। |
| पासवर्ड, keys, client secrets | कहीं नहीं। | OIDC इनकी ज़रूरत खत्म कर देता है। अगर आप इनमें से कोई जोड़ते हैं, तो उसे environment secret के रूप में रखें और कभी प्रिंट न करें। |

## चरण 5: टेम्पलेट कॉपी करें और अनुकूलित करें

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

पुश करने से पहले इनमें बदलाव करें:

| स्थान | क्या |
| --- | --- |
| `env:` हर फ़ाइल के शीर्ष पर | `AGENT_DIR`, `SERVICE` (में service का नाम `azure.yaml`), `SMOKE_CASES`, और पिन किए गए संस्करण। |
| `paths:` फ़िल्टर | फ़िल्टर पढ़ नहीं सकते `env`, इसलिए literal paths भी बदलें। |
| `PASS_RATE`, `MAX_ROWS` | में gate threshold और dataset के आकार की सीमा `evaluate-agent.yml`. |
| `evals/azure.eval.yaml` | `target.name` और अपना dataset। |

टेम्पलेट में हर action को पूरी commit SHA पर पिन किया गया है और अंत में टिप्पणी में संस्करण दिया गया है। हर pin खुद जाँचें। यह कमांड उस commit को दिखाता है जिस पर tag इंगित करता है:

```bash
gh api repos/actions/checkout/commits/v7.0.1 --jq .sha
```

के लिए `actions/checkout` पर `v7.0.1` यह दिखाता है `3d3c42e5aac5ba805825da76410c181273ba90b1`, जो टेम्पलेट का मान है।

## डिप्लॉय workflow कैसे काम करता है

`deploy-hosted-agent.yml` पुश होने पर चलता है `main` जिसमें agent, smoke cases या workflow में बदलाव हो, और मांग पर भी। इसके शीर्ष-स्तर के `permissions` खाली हैं। हर job को सिर्फ़ वही अनुमतियाँ मिलती हैं जिनकी उसे ज़रूरत है, और केवल दो deploy jobs को `id-token: write`.

### बिल्ड और परीक्षण

`build-test` को Azure तक पहुँच नहीं है। यह agent की निर्भरताएँ इंस्टॉल करता है, उसके unit tests चलाता है (और कोई test न होने पर विफल हो जाता है, क्योंकि बिना tests वाली पाइपलाइन किसी चीज़ को रोकती नहीं), मान्य करता है `smoke-cases.json` के साथ `jq`, फिर चलाता है `azd ai agent doctor --local-only` placeholder मानों के साथ।

### स्टेजिंग में डिप्लॉय करें

`deploy-staging` में चलता है `staging` environment, एक बार में एक (`cancel-in-progress: false`, ताकि नया रन डिप्लॉयमेंट को बीच में रोकने के बजाय प्रतीक्षा करे)। यह OIDC से साइन इन करता है, फिर:

```bash
azd config set auth.useAzCliAuth true
azd env new staging --subscription "$AZURE_SUBSCRIPTION_ID" --location "$AZURE_LOCATION" --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT "$FOUNDRY_PROJECT_ENDPOINT"
azd deploy --no-prompt
azd ai agent show "$SERVICE" -o json
```

`azd env new` नए runner पर चलता है, इसलिए workflow agent के हर `azure.yaml` के लिए मान सेट करता है: tenant, project endpoint और id, model deployment और vector store। workflow `show` आउटपुट को यहाँ की फ़ाइल में लिखता है `$RUNNER_TEMP` और केवल संस्करण तथा स्थिति प्रिंट करता है। स्थिति `active`होनी चाहिए। फिर smoke cases ठीक इसी संस्करण पर चलते हैं।

डिप्लॉय करने से पहले, workflow सुनिश्चित करता है कि `azure.yaml` agent के `.agentignore`में सूचीबद्ध है। azd पैकेज बनाता है `azure.yaml` कोड के साथ, जब तक आप उसे बाहर न रखें, और production job संपादित करता है `azure.yaml` runner के workspace में। इसे बाहर न रखने पर routing में बदलाव पैकेज बदल देगा और नया संस्करण बनाएगा।

### प्रोडक्शन में प्रोमोट करें

`promote-production` समीक्षक की प्रतीक्षा करता है। समीक्षक पुश के कई घंटे बाद स्वीकृति दे सकता है, इसलिए job एक सुरक्षा जाँच से शुरू होता है: अगर `main` में इस रन द्वारा बनाए गए commit से नया commit है, तो यह रुक जाता है। इसके बजाय नए रन को स्वीकृत करें। फिर:

1. **वह संस्करण ढूँढें जो अभी production में चल रहा है.** नए runner में agent के लिए azd state नहीं होता, इसलिए job Foundry REST API से पूछता है कि endpoint कौन-सा संस्करण चला रहा है। 404 का अर्थ है कि यह पहली रिलीज़ है।
2. **Production को उस संस्करण पर पिन करें.** जब तक version selector कुछ और न बताए, endpoint सबसे नए संस्करण का अनुसरण करता है, और `azd deploy` selector लागू करता है `azure.yaml`। इसलिए job मौजूदा संस्करण के लिए 100 प्रतिशत वाला नियम इसमें लिखता है `azure.yaml`, फिर चलाता है `azd ai agent endpoint update "$SERVICE" --force --no-prompt` और परिणाम की जाँच करता है `azd ai agent endpoint show "$SERVICE" -o json`। कोई नया संस्करण नहीं बनाया जाता।
3. **उम्मीदवार डिप्लॉय करें.** `azd deploy --no-prompt` नया संस्करण बनाता है। Production अब भी पिन किए गए संस्करण को चलाता है।
4. **उम्मीदवार का smoke test करें** version-pinned session के ज़रिए। pinned session तब तक उम्मीदवार पर बना रहता है जब तक उसका compute चल रहा हो। idle timeout के बाद (डिफ़ॉल्ट रूप से 15 मिनट) यह endpoint के संस्करण पर फिर से शुरू होता है।
5. **प्रोमोट करें.** उम्मीदवार के लिए 100 प्रतिशत वाला नियम लिखें और फिर चलाएँ `endpoint update` ।
6. **सत्यापित करें.** बिना session वाला नया अनुरोध प्रोमोट किए गए संस्करण से आना चाहिए। प्रतिक्रिया उसमें संस्करण की जानकारी देती है `agent_reference.version`.
7. **क्लाइंट जिस तरह देखते हैं, उसी तरह फिर smoke test करें**, बिना किसी संस्करण के।
8. **विफलता पर वापस जाएँ.** अगर प्रोमोशन के बाद का कोई भी चरण विफल होता है, तो job फिर से पिछले संस्करण पर पिन कर देता है। यह उम्मीदवार को कभी हटाता नहीं है। देखें [rollback.md](rollback.md).

तीन बातें महत्वपूर्ण हैं, और इस पाठ के रीप्ले में इन तीनों की पुष्टि हुई:

- selector एक literal है। azd विस्तार नहीं करता `${VAR}` के अंदर `agentEndpoint`, इसलिए job runner के workspace में फ़ाइल संपादित करता है। यह बदलाव कभी commit नहीं होता।
- selector केवल 100 प्रतिशत पर एक नियम स्वीकार करता है। दो नियमों में बाँटने की कोशिश HTTP 400 के साथ अस्वीकार हुई, इसलिए टेम्पलेट सारा ट्रैफ़िक एक ही संस्करण पर भेजते हैं।
- पहली रिलीज़ पर gate नहीं लगाया जा सकता। पिन करने के लिए कुछ नहीं होता और डिफ़ॉल्ट selector सबसे नया संस्करण चलाता है। फिर भी स्वीकृति और स्टेजिंग smoke test इसकी सुरक्षा करते हैं।

## चरण 6: मूल्यांकन के आधार पर पुल अनुरोधों पर रोक लगाएँ

`evaluate-agent.yml` में दो jobs हैं।

**`offline-checks`** हर पुल अनुरोध के लिए चलता है, forks सहित। यह agent के tests चलाता है, smoke cases को मान्य करता है, जाँचता है कि evaluation definition में एक agent target और कम-से-कम एक evaluator है, और विफल होता है अगर dataset खाली है, किसी पंक्ति में `query`नहीं है, या उसमें `MAX_ROWS` से अधिक पंक्तियाँ हैं। यह कोई token खर्च नहीं करता।

**`live-eval`** केवल तभी चलता है जब ये सभी शर्तें पूरी हों: repository variable `AGENT_EVAL_ENABLED` हो `true`, पुल अनुरोध उसी repository से आया हो, draft न हो और लेखक Dependabot न हो। Fork और Dependabot के पुल अनुरोधों को secrets या OIDC token नहीं मिलता, इसलिए वे इस job तक कभी नहीं पहुँचते। यह job:

1. पुल अनुरोध के कोड को इस नाम वाले **अस्थायी agent** के रूप में डिप्लॉय करता है `<agent>-pr<number>-<run id>`, runner की कॉपी में service को नया नाम देकर `azure.yaml`। हर पुल अनुरोध अपने कोड का परीक्षण करता है और असली agent को कभी नहीं छूता।
2. अस्थायी agent के smoke tests चलाता है। पाँच कम-खर्च वाले अनुरोध यह साबित करते हैं कि मूल्यांकन में judge tokens खर्च होने से पहले डिप्लॉयमेंट काम कर रहा है।
3. रन के लिए अद्वितीय नाम से evaluation रजिस्टर करता है, उसे शुरू करता है और प्रतीक्षा करता है:

   ```bash
   azd ai eval create "$EVAL_NAME" --from-file azure.eval.yaml --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run start --eval "$EVAL_NAME" --path azure.eval.yaml --name "$EVAL_NAME" --no-wait --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run show "$RUN_ID" --eval "$EVAL_NAME" --path azure.eval.yaml --wait --fail-on "pass-rate=0.8" --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   ```

4. एक **साक्ष्य** आर्टिफ़ैक्ट बनाता है `evals/evidence.jq`, job में सारांश तालिका लिखता है और gate विफल होने पर जाँच को विफल करता है।
5. हमेशा, विफलता या रद्द होने पर भी, evaluation और अस्थायी agent को मिटा देता है:

   ```bash
   azd ai eval delete "$EVAL_NAME" --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
   azd ai agent delete "$SERVICE" --force --no-prompt
   ```

### पास दर कैसे काम करती है

`--fail-on "pass-rate=0.8"` पास हुई पंक्तियों की संख्या को कुल पंक्तियों से विभाजित करता है। विफल, त्रुटि वाली और छोड़ी गई सभी पंक्तियाँ रन के विरुद्ध गिनी जाती हैं, इसलिए एक टूटी हुई पंक्ति का असर एक गलत उत्तर जितना ही होता है।

इसमें दी गई परिभाषा `evals/azure.eval.yaml` अंतर्निहित `builtin.relevance` evaluator का उपयोग करती है, जो हर उत्तर को 1 से 5 तक अंक देता है। कोई पंक्ति तब पास होती है जब उसका स्कोर evaluator की सीमा तक पहुँचता है; यह सीमा 3 होती है, जब तक आप `initializationParameters.threshold`सेट न करें। रीप्ले ने पुष्टि की कि प्रति-evaluator threshold लागू होता है। Judge model यहाँ से आता है `MODEL_DEPLOYMENT`, इसलिए रन के लिए किसी अन्य deployment की ज़रूरत नहीं है।

रीप्ले में दो बातों ने समय लिया:

- **प्रतिक्रिया को मैप करें `{{sample.output_text}}`.** डिफ़ॉल्ट मैपिंग भेजती है `sample.output_items`, जो उन पंक्तियों पर त्रुटि देता है जहाँ agent ने होस्ट किए गए MCP tool को कॉल किया था। त्रुटि वाली पंक्तियाँ पास दर के विरुद्ध गिनी जाती हैं।
- **पहले रन के लिए evaluation का नाम इस्तेमाल करें, उसकी id नहीं.** `azd ai eval run start` को इसकी ज़रूरत है `--eval <name>` और `--path`। नए runner का `create` हमेशा नया evaluation group बनाता है, इसीलिए हर रन का अपना नाम होता है और उसे मिटा दिया जाता है।

### Exit codes

Learn कहता है कि गुणवत्ता में कमी और परिचालन विफलता, दोनों के लिए कमांड 1 के साथ exit करता है। रीप्ले में, azd 1.40.2 और `azure.ai.evaluations` 1.0.0-beta.2 के साथ exit code था **2** गुणवत्ता में कमी के लिए और **1** परिचालन त्रुटि के लिए। workflow किसी भी गैर-शून्य exit code को विफलता मानता है, इसलिए वह दोनों के अंतर पर निर्भर नहीं करता। आपकी अपनी scripts को भी ऐसा ही करना चाहिए।

### साक्ष्य में क्या शामिल है

कच्चे निर्यात में एजेंट के पूरे जवाब, रिपोर्ट का लिंक और उपयोगकर्ता का नाम होता है, इसलिए वर्कफ़्लो इसे कभी अपलोड नहीं करता। `evals/evidence.jq` यह केवल अनुमति-सूची से चुनी गई चीज़ों की प्रतिलिपि बनाता है: गेट सेटिंग, रन की स्थिति और गणनाएँ, टोकन का उपयोग, और हर पंक्ति के लिए क्वेरी, एजेंट संस्करण, मूल्यांकनकर्ता, स्कोर, सीमा, लेबल और 300 वर्णों तक सीमित जज का कारण। कारण में जवाब के कुछ शब्द उद्धृत हो सकते हैं, इसलिए इस आर्टिफ़ैक्ट को संवेदनशील मानें। इसे 14 दिनों तक रखा जाता है। सफ़ाई वाले चरण में कच्ची फ़ाइलें हटा दी जाती हैं।

### गेट स्वयं चलाएँ

CI पर भरोसा करने से पहले, अपने डिप्लॉय किए गए एजेंट पर गेट चलाएँ। `evals/azure.eval.yaml` को लक्षित करता है `dev-onboarding`.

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

का पथ लें `<run-id>` के आउटपुट से। गेट का एग्ज़िट कोड आगे दें `run start` को। `--arg gate_exit`. `export.json` इसमें पूरे जवाब और रिपोर्ट का लिंक होता है, इसलिए इसे git से बाहर रखा गया है। काम पूरा होने पर इसे हटा दें। PowerShell में, `"$FOUNDRY_PROJECT_ENDPOINT"` की जगह `$env:FOUNDRY_PROJECT_ENDPOINT` का उपयोग करें `cd lesson-13-agent-cicd\evals`.

### विकल्प (बीटा)

Learn में `microsoft/ai-agent-evals` GitHub Action (`v3-beta`)का भी वर्णन है, जो एजेंट आईडी को `name:version`के रूप में लेता है। यह **बीटा**, है, यह बदलता रहने वाला टैग है, और इस पाठ में इसे चलाकर नहीं देखा गया। अगर आप इसे अपनाते हैं, तो यहाँ की हर दूसरी कार्रवाई की तरह इसे भी समीक्षित कमिट पर पिन करें।

### Evals API पर एक टिप्पणी

OpenAI Python SDK एक सूचना दिखाता है कि OpenAI प्लेटफ़ॉर्म का Evals API बंद किया जा रहा है और इसकी बंद होने की तारीख 30 नवंबर 2026 है। इस पाठ के मूल्यांकन रन 10 दिसंबर 2026 को फिर भी सफल रहे, और उस दिन जाँचे गए Learn पृष्ठ `azd ai eval` और GitHub Action में इस अवमूल्यन का उल्लेख नहीं है। यह पाठ `azd ai eval`का उपयोग करता है, जिसे Learn पाइपलाइन के लिए दस्तावेज़ित करता है। इसके आधार पर कुछ बनाने से [पहले स्रोत](#sources) के Learn पृष्ठ फिर से पढ़ें और बदलावों पर नज़र रखें।

## ब्रांच सुरक्षा

को सुरक्षित करें `main` में **सेटिंग्स** > **ब्रांच** (या नियम-समूह में):

- मर्ज करने से पहले पुल अनुरोध अनिवार्य करें, और Code Owners से अनुमोदन लेना आवश्यक करें। एक `CODEOWNERS` प्रविष्टि जोड़ें `.github/workflows/` ताकि वर्कफ़्लो में बदलावों की समीक्षा पाइपलाइन के स्वामियों द्वारा आवश्यक हो।
- स्थिति जाँचें अनिवार्य करें **ऑफ़लाइन जाँचें** और **पुल अनुरोध के एजेंट का मूल्यांकन करें**.
- मर्ज करने से पहले ब्रांच को नवीनतम स्थिति में रखना अनिवार्य करें।
- फ़ोर्स पुश और हटाने की कार्रवाई रोकें।

जो आवश्यक जॉब **छोड़ा गया** के रूप में रिपोर्ट करता है `Success` और मर्ज को नहीं रोकता। इसी तरह फ़ोर्क पुल अनुरोध, ड्राफ़्ट पुल अनुरोध और सेट न किया गया `AGENT_EVAL_ENABLED` लाइव गेट से निकल जाते हैं। फ़ोर्क से योगदान के मामले में, बदलाव की समीक्षा करें, फिर ब्रांच को अपने रिपॉज़िटरी में पुश करें ताकि पुल अनुरोध उसी रिपॉज़िटरी से आए और गेट चले। अगर `AGENT_EVAL_ENABLED` मौजूद न हो, तो इसे पास हुआ गेट नहीं, बल्कि बंद किया गया गेट मानें।

## लागत नियंत्रण

| उपाय | टेम्पलेट इसका उपयोग कैसे करते हैं |
| --- | --- |
| पथ फ़िल्टर | दोनों वर्कफ़्लो तभी चलते हैं जब एजेंट, मूल्यांकन, स्मोक केस या वर्कफ़्लो फ़ाइल में बदलाव होता है। |
| समवर्ती रन | मूल्यांकन उसी पुल अनुरोध के पुराने रन को रद्द कर देता है। डिप्लॉय जॉब इसके बजाय कतार में लगते हैं, इसलिए डिप्लॉयमेंट बीच में कभी नहीं रुकता। |
| छोड़ने के नियम | ड्राफ़्ट पुल अनुरोध, फ़ोर्क पुल अनुरोध और Dependabot पुल अनुरोध कभी लाइव जॉब शुरू नहीं करते। |
| एक स्विच | लाइव जॉब तब तक बंद रहता है जब तक `AGENT_EVAL_ENABLED` न हो `true`. |
| पंक्ति सीमा | `MAX_ROWS` (25) कोई भी टोकन खर्च होने से पहले ऑफ़लाइन जॉब को विफल कर देती है। |
| छोटे डेटासेट | पाँच पंक्तियों के मूल्यांकन में जज के लगभग 10 से 12 हज़ार टोकन लगे और इसे पूरा होने में 50 से 75 सेकंड लगे। |

जज कॉल डिप्लॉयमेंट की प्रति-मिनट टोकन सीमा में गिने जाते हैं, इसलिए एक साथ मूल्यांकन करने वाले दो पुल अनुरोध छोटे डिप्लॉयमेंट पर HTTP 429 का सामना कर सकते हैं। ऐसा होने पर CI के लिए अलग डिप्लॉयमेंट इस्तेमाल करें। अगर सफ़ाई चरण से पहले रनर बंद हो जाए, तो अस्थायी एजेंट और मूल्यांकन वहीं रह जाते हैं। समय-समय पर बची हुई चीज़ें साफ़ करें: एजेंटों के नाम `<agent>-pr<number>-<run id>`होते हैं, मूल्यांकनों के नाम `pr<number>-<run id>-<attempt>`होते हैं। किसी मूल्यांकन को हटाने से वह डेटासेट नहीं हटता जिसे उसने पढ़ा था: इस पाठ के कमांड दोबारा चलाने के बाद, ऐसे नाम वाले डेटासेट `eval-data-<timestamp>` जिनकी पंक्तियाँ `evals/dataset.jsonl` से मेल खाती थीं, प्रोजेक्ट में अब भी मौजूद थे, इसलिए उन्हें भी साफ़ करें (देखें [सफ़ाई](#clean-up))। पुल अनुरोध गेट को किसी शेड्यूल पर दोबारा न चलाएँ। प्रोडक्शन का लगातार मूल्यांकन करना [पाठ 12](../lesson-12-production-monitoring/README.md).

## रोलबैक

`rollback.md` रनबुक है। संक्षेप में: रोलबैक रूटिंग में बदलाव है, दोबारा डिप्लॉयमेंट नहीं। एंडपॉइंट को आख़िरी सही संस्करण पर पिन करें `azd ai agent endpoint update`से, फिर सत्यापित करें कि कौन-सा संस्करण जवाब दे रहा है। जल्दबाज़ी में ख़राब संस्करण न हटाएँ। Learn स्पष्ट रूप से कहता है कि हटाना रोलबैक नहीं है।

## पाइपलाइन को मज़बूत बनाएँ

| अभ्यास | क्यों |
| --- | --- |
| हर कार्रवाई को पूरे कमिट SHA पर पिन करें और पीछे टिप्पणी में उसका संस्करण लिखें | टैग बदलते रहते हैं। अगर किसी टैग से छेड़छाड़ हो जाए, तो वह आपकी अनुमतियों के साथ आपकी पाइपलाइन में चलता है। |
| Dependabot को पिन अपडेट करने दें | नीचे दिया स्निपेट देखें। यह SHA और टिप्पणी, दोनों को साथ में अपडेट करता है। |
| वह रिपॉज़िटरी नीति चालू करें जो कार्रवाइयों के लिए पूरे आकार के कमिट SHA अनिवार्य करती है | तब प्लेटफ़ॉर्म समीक्षा पर निर्भर रहने के बजाय बिना पिन की गई कार्रवाई को अस्वीकार कर देता है। |
| `permissions: {}` सबसे ऊपर, फिर हर जॉब के लिए | किसी जॉब को वही मिलता है जिसकी उसने माँग की है। `id-token: write` केवल उन जॉब पर दिखाई देता है जो Azure में साइन इन करते हैं। |
| `persist-credentials: false` चेकआउट के समय | जॉब का टोकन चेकआउट किए गए रिपॉज़िटरी में नहीं छोड़ा जाता। |
| कभी उपयोग न करें `pull_request_target` पुल अनुरोध के कोड के साथ | यह सीक्रेट के साथ चलता है। ये टेम्पलेट उपयोग करते हैं `pull_request`. |
| कभी न रखें `${{ github.event.* }}` टेक्स्ट को `run:` | अविश्वसनीय शीर्षक और ब्रांच नाम शेल कोड बन सकते हैं। उन्हें इनके ज़रिए पास करें `env:`. |
| प्रिंट न करें `azd env get-values` या कच्चा `azd ai agent show` आउटपुट | इनमें आईडी और एंडपॉइंट शामिल होते हैं। केवल वे दो फ़ील्ड प्रिंट करें जिनकी आपको ज़रूरत है। |
| आईडी को चरण के `env:` ब्लॉक से बाहर रखें जिन्हें आप छिपा नहीं सकते | GitHub चरण के `env:` मानों को उसके लॉग की शुरुआत में प्रिंट करता है, इसलिए टेम्पलेट रन आईडी को फ़ाइलों के ज़रिए पास करते हैं `$RUNNER_TEMP`. |
| में होने वाले बदलावों की समीक्षा करें `.github/workflows/` Code Owners के ज़रिए | उसी रिपॉज़िटरी का पुल अनुरोध Azure तक पहुँच पाने वाले वर्कफ़्लो को संपादित कर सकता है। `evaluation` एनवायरनमेंट का अनुमोदन दूसरा नियंत्रण है। |

Dependabot केवल यहाँ के वर्कफ़्लो पढ़ता है `.github/workflows/`इसलिए पहले टेम्पलेट कॉपी करें। इसे इस रूप में सहेजें `.github/dependabot.yml`:

```yaml
version: 2
updates:
  - package-ecosystem: github-actions
    directory: /
    schedule:
      interval: weekly
```

## समस्या निवारण

| लक्षण | कारण | समाधान |
| --- | --- | --- |
| `azure/login` विफल होता है `AADSTS70021`और कोई मेल खाता फ़ेडरेटेड आइडेंटिटी रिकॉर्ड नहीं मिलता | जॉब के OIDC सब्जेक्ट के लिए कोई फ़ेडरेटेड क्रेडेंशियल नहीं है। जिन जॉब में `environment:` होता है, वे एनवायरनमेंट सब्जेक्ट का उपयोग करते हैं, और `azd pipeline config` उन्हें बनाता नहीं है। | इसके लिए एक क्रेडेंशियल जोड़ें `repo:<owner>/<repo>:environment:<name>` ([चरण 3](#add-the-environment-credentials)). |
| `azure/login` ID टोकन प्राप्त नहीं कर सकता | जॉब में `id-token: write`. | अनुमति नहीं है। वह अनुमति सिर्फ़ इसी जॉब में जोड़ें। |
| `azd deploy` या `azd ai agent delete` प्राधिकरण त्रुटि के साथ विफल होता है (आमतौर पर HTTP 403) | आइडेंटिटी के पास प्रोजेक्ट पर Foundry User या Contributor भूमिका नहीं है। | प्रोजेक्ट के स्तर पर दोनों भूमिकाएँ दें। |
| `azd ai agent show` नए azd एनवायरनमेंट पर विफल होता है | `show` उन मानों को पढ़ता है जिन्हें `azd deploy` azd एनवायरनमेंट में लिखता है, और नए रनर में वे अभी मौजूद नहीं होते। | चलाएँ `show` के बाद `azd deploy` उसी जॉब में। `azd ai agent endpoint show` नए एनवायरनमेंट पर काम करता है। |
| `azd ai agent doctor` (के बिना `--local-only`) पर विफल होता है **होस्ट किए गए एजेंट सक्रिय हैं** | एजेंट अभी तक उस प्रोजेक्ट पर डिप्लॉय नहीं किया गया है। | चलाएँ `azd deploy`। पाइपलाइन केवल `--local-only` को डिप्लॉय करने से पहले उपयोग करती है। |
| "अगर कोई नया कमिट आ गया हो तो रोकें" | आपने पुराने रन को मंज़ूरी दी या फिर से चलाया। | नवीनतम रन को मंज़ूरी दें। रोलबैक फिर से पिन करना है, दोबारा रन करना नहीं ([rollback.md](rollback.md)). |
| स्मोक केस विफल होता है `contains_any` | या तो वास्तविक रिग्रेशन है, या शब्दावली बदल गई है। | जॉब लॉग में जवाब पढ़ें, अपने लैपटॉप से वही केस चलाएँ ([चरण 2](#step-2-replay-the-smoke-cases))फिर निर्देश ठीक करें या स्वीकार्य शब्दों का दायरा बढ़ाएँ। |
| मूल्यांकन में `errored` पंक्तियाँ हैं | डिफ़ॉल्ट जवाब मैपिंग टूल-कॉल वाली पंक्तियों पर त्रुटि देती है। | मैप करें `response` को `{{sample.output_text}}`. |
| `azd ai eval run start --eval <id>` विफल होता है | पहले रन में मूल्यांकन का नाम और `--path`. | चाहिए। नाम पास करें, जैसा वर्कफ़्लो करता है। |
| गेट चरण 2 के साथ बाहर निकलता है | गुणवत्ता में कमी (देखें [एग्ज़िट कोड](#exit-codes)). | जॉब की सारांश तालिका पढ़ें, फिर एजेंट या सीमा ठीक करें। |
| `azd ai eval` चेतावनी देता है कि एक्सटेंशन की स्थिति पढ़ी नहीं जा सकी | `delete` azd प्रोजेक्ट के बाहर चला। यह चेतावनी नुकसानरहित है। | इसे अनदेखा करें। जाँचें कि मूल्यांकन हट गया है। |
| मूल्यांकन में HTTP 429 आता है | जज डिप्लॉयमेंट का कोटा समाप्त हो गया है। | इंतज़ार करें और फिर से चलाएँ, कोटा बढ़ाएँ, या CI के लिए अलग डिप्लॉयमेंट इस्तेमाल करें। |
| "No tests/परीक्षण_*.py" त्रुटि | एजेंट में कोई यूनिट टेस्ट नहीं है। | टेस्ट जोड़ें। बिना टेस्ट वाली पाइपलाइन किसी चीज़ पर गेट नहीं लगाती। |
| इन नामों वाले एजेंट बच गए हैं `<agent>-pr<number>-<run id>` | सफ़ाई चरण नहीं चला। | उन्हें Foundry पोर्टल में हटाएँ। |

## सफ़ाई

अगर आपने अभ्यास के लिए कोई वास्तविक पाइपलाइन बनाई है, तो बनाई गई चीज़ें हटा दें:

```bash
azd ai agent delete dev-onboarding --force --no-prompt
azd ai eval delete dev-onboarding-pr-gate --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
az ad app delete --id <client-id>
```

पहला कमांड उस एजेंट को हटाता है जिसे `dev-onboarding` सेवा `azure.yaml` में वर्णित करती है, और उसके सभी संस्करण भी। इसे एजेंट फ़ोल्डर में चलाएँ: azd सेवा का नाम यहाँ से ढूँढ़ता है `azure.yaml`इसलिए अगर एजेंट का नाम सेवा के नाम से अलग हो, तो कमांड अस्वीकार हो जाता है। किसी एक संस्करण को हटाने के लिए `--version <number>` जोड़ें। `azd ai eval delete` मूल्यांकन और उसके रन हटाता है, वह डेटासेट नहीं जिसे उसने पढ़ा था। ऐसे नाम वाले डेटासेट `eval-data-<timestamp>` जिनकी पंक्तियाँ आपके `evals/dataset.jsonl` से मेल खाती हैं, प्रोजेक्ट में बने रहते हैं, इसलिए उन्हें भी सूचीबद्ध करके हटाएँ। डेटासेट कमांड अलग Beta एक्सटेंशन से आते हैं, और `azure.ai.dataset` बताता है कि इसे कैसे इंस्टॉल करें। [पाठ 9](../lesson-9-agent-optimizer/README.md#clean-up) इंस्टॉल करने का तरीका, कमांड और प्रीफ़िक्स से डेटासेट हटाने से पहले उसकी पंक्तियाँ जाँचने का कारण दिखाता है। फिर यहाँ के एनवायरनमेंट हटाएँ **सेटिंग्स** > **एनवायरनमेंट** और `AGENT_EVAL_ENABLED` वेरिएबल, तथा कॉपी किए गए वर्कफ़्लो हटाएँ। ऐप रजिस्ट्रेशन हटाने से उसके फ़ेडरेटेड क्रेडेंशियल भी हट जाते हैं।

## क्या सत्यापित किया गया

10 दिसंबर 2026 को azd 1.40.2, `azure.ai.agents` 1.3.1 और `azure.ai.evaluations` 1.0.0-beta.2 (**बीटा**).

**लाइव रन** एक अस्थायी Microsoft Foundry प्रोजेक्ट पर, वर्कफ़्लो द्वारा चलाए जाने वाले कमांड डेवलपर आइडेंटिटी के साथ हाथ से चलाकर:

- पाठ 4 के `azure.yaml` को एक अस्थायी फ़ोल्डर में अपनाना, साथ में `azd ai agent init --template`, फिर `azd deploy --no-prompt`.
- पाँच स्मोक केस (में से 5 सफल रहे), दोनों ही [चरण 2](#step-2-replay-the-smoke-cases) में रनर स्क्रिप्ट के ज़रिए और [`rollback.md`](rollback.md)में सामान्य अनुरोध के रूप में, bash और PowerShell दोनों में।
- एंडपॉइंट को किसी संस्करण पर पिन करना, नया संस्करण डिप्लॉय करना, उसे प्रमोट करना, द्वारा सर्व किए गए संस्करण की जाँच करना `agent_reference.version`, रोलबैक करना, और `azd ai agent delete --version`.
- मूल्यांकन `.agentignore` में बदलाव: पाठ 4 के अपने `.agentignore`, `azd package` कोड पैकेज में `azure.yaml` रखता है। `azure.yaml` को बाहर रखने पर, संस्करण चयनकर्ता बदलने और `azd deploy --no-prompt` को फिर से चलाने से कोई नया संस्करण नहीं बना।
- मूल्यांकन गेट: `create`, `run start`, `run show --wait --fail-on`, `run output export`, और `delete`, जिसमें साक्ष्य फ़िल्टर, हर मूल्यांकनकर्ता के लिए अलग सीमा और एग्ज़िट कोड शामिल हैं।
- हर पुल अनुरोध के लिए अस्थायी एजेंट बनाने वाला फ़्लो, सफ़ाई सहित।
- `azd ai agent doctor --local-only` (7 सफल, 0 विफल, 8 छोड़े गए).

**ऑफ़लाइन जाँचा गया:** `tests/test_agent_cicd.py` दोनों वर्कफ़्लो को पार्स करता है और इस README में पिन, अनुमतियाँ, ट्रिगर, स्मोक परीक्षण, मूल्यांकन फ़ाइलें, साक्ष्य फ़िल्टर और कमांड व फ़्लैग जाँचता है। `actionlint` ShellCheck 1.7.12 ने दोनों टेम्पलेट के लिए कोई समस्या नहीं बताई।

**नहीं चलाया गया:**

- GitHub-होस्टेड वर्कफ़्लो रन, इसलिए पर्यावरण अनुमोदन, रनर से OIDC साइन-इन, किसी जॉब के अनुमोदन की प्रतीक्षा करते समय समवर्ती व्यवहार और आर्टिफ़ैक्ट अपलोड का परीक्षण नहीं हुआ।
- `azd pipeline config` और `az ad app federated-credential create`. इनके विवरण सहायता टेक्स्ट और azd सोर्स से लिए गए हैं।
- यह `microsoft/ai-agent-evals` एक्शन।
- Azure भूमिकाओं का न्यूनतम सेट। रीप्ले में डेवलपर पहचान का उपयोग किया गया।
- क्या किसी एजेंट को हटाने से उसकी Entra एजेंट पहचान भी हट जाती है।
- अलग-अलग स्टेजिंग और प्रोडक्शन प्रोजेक्ट। रीप्ले में दोनों स्टेज के लिए एक ही प्रोजेक्ट का उपयोग किया गया।

## स्रोत

- [होस्ट किए गए एजेंटों के लिए CI सेट अप करें/Azure Developer CLI के साथ CD](https://learn.microsoft.com/azure/foundry/agents/how-to/set-up-ci-cd-cli) (पूर्वावलोकन)
- [होस्ट किए गए एजेंट के लिए CI सेट अप करें/CD](https://learn.microsoft.com/azure/foundry/agents/quickstarts/set-up-cicd-hosted-agent)
- [GitHub Action में मूल्यांकन चलाने का तरीका](https://learn.microsoft.com/azure/foundry/how-to/evaluation-github-action) (पूर्वावलोकन)
- [azd CLI के साथ एजेंट मूल्यांकन चलाएँ](https://learn.microsoft.com/azure/foundry/observability/how-to/azure-developer-cli-evaluation) (पूर्वावलोकन)
- [Microsoft Foundry मूल्यांकन एक्सटेंशन का अवलोकन](https://learn.microsoft.com/azure/developer/azure-developer-cli/extensions/foundry-evaluations-extension)
- [Azure Developer CLI के साथ होस्ट किए गए एजेंटों को प्रोडक्शन में प्रमोट करें](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-production)
- [होस्ट किए गए एजेंटों को प्रबंधित करें](https://learn.microsoft.com/azure/foundry/agents/how-to/manage-hosted-agent)
- [Microsoft Foundry में एजेंट विकास जीवनचक्र](https://learn.microsoft.com/azure/foundry/agents/concepts/development-lifecycle)
- [Foundry Agent Service में होस्ट किए गए एजेंट](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [मॉडल सेवानिवृत्ति समय-सारणी](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [OpenID Connect के ज़रिए GitHub Actions से Azure में प्रमाणित करें](https://learn.microsoft.com/azure/developer/github/connect-from-azure-openid-connect)
- [CI/CD पाइपलाइन के लिए Azure Developer CLI सहायता देखें/पाइपलाइन](https://learn.microsoft.com/azure/developer/azure-developer-cli/configure-devops-pipeline)
- [azd 1.40.2 रिलीज़ नोट्स](https://github.com/Azure/azure-dev/releases/tag/azure-dev-cli_1.40.2)
- [OpenID Connect के साथ सुरक्षा को मज़बूत करने के बारे में](https://docs.github.com/en/actions/security-for-github-actions/security-hardening-your-deployments/about-security-hardening-with-openid-connect)
- [डिप्लॉयमेंट के लिए परिवेशों का प्रबंधन](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments)
- [सुरक्षित उपयोग संदर्भ](https://docs.github.com/en/actions/reference/security/secure-use)
- [Dependabot के साथ अपने Actions को अद्यतन रखना](https://docs.github.com/en/code-security/dependabot/working-with-dependabot/keeping-your-actions-up-to-date-with-dependabot)
- [जॉब निष्पादन नियंत्रित करने के लिए शर्तों का उपयोग](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-jobs-with-conditions)
- [`JFolberth/ai-smoketest`](https://github.com/JFolberth/ai-smoketest) और [`microsoft/ai-agent-evals`](https://github.com/microsoft/ai-agent-evals)

## अगले चरण

- रिलीज़ के बाद एजेंट की निगरानी करें: [पाठ 12: प्रोडक्शन निगरानी](../lesson-12-production-monitoring/README.md).
- अगली रिलीज़ से पहले एजेंट के ट्रेस के आधार पर उसमें सुधार करें: [पाठ 9: Agent Optimizer](../lesson-9-agent-optimizer/README.md).
- अपने एजेंट के लिए निर्धारित कार्य चलाएँ: [पाठ 10: रूटीन](../lesson-10-routines/README.md).
- एजेंट को मेमोरी और कौशल दें: [पाठ 14: मेमोरी और कौशल](../lesson-14-memory-and-skills/README.md).
- डिप्लॉयमेंट पर फिर से विचार करें: [पाठ 4](../lesson-4-agentdeployment/README.md) और [पाठ 5](../lesson-5-hosted-agents-production/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**अस्वीकरण**:
इस दस्तावेज़ का अनुवाद AI अनुवाद सेवा [Co-op Translator](https://github.com/Azure/co-op-translator) का उपयोग करके किया गया है। जबकि हम सटीकता के लिए प्रयास करते हैं, कृपया ध्यान दें कि स्वचालित अनुवादों में त्रुटियाँ या अशुद्धियाँ हो सकती हैं। मूल दस्तावेज़ अपनी मूल भाषा में ही प्रामाणिक स्रोत माना जाना चाहिए। महत्वपूर्ण जानकारी के लिए, पेशेवर मानव अनुवाद की सिफारिश की जाती है। इस अनुवाद के उपयोग से उत्पन्न किसी भी गलतफहमी या गलत व्याख्या के लिए हम उत्तरदायी नहीं हैं।
<!-- CO-OP TRANSLATOR DISCLAIMER END -->