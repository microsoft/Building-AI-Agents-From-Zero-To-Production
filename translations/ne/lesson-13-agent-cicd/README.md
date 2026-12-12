# पाठ १३: CI/CD मार्फत एजेन्टहरू डेलिभर गर्नुहोस्/CD

पाठ ४ र ५ मा तपाईंले Developer Onboarding एजेन्टलाई हातैले डिप्लोय गर्नुभयो `azd deploy`। पहिलो रिलिजका लागि त्यो ठीक हुन्छ। दसौँ पटकका लागि हुँदैन: कुन संस्करण लाइभ छ भनेर कसैलाई याद हुँदैन, कसैले जाँचहरू फेरि चलाउँदैन, र खराब prompt परिवर्तन कसैले पढ्नुअघि नै प्रयोगकर्तासम्म पुग्छ।

यस पाठमा तपाईंले यही एजेन्टको वरिपरि एउटा pipeline बनाउनुहुन्छ। प्रत्येक pull request को मूल्याङ्कन हुन्छ। प्रत्येक merge लाई build, test, staging मा deploy र smoke test गरिन्छ, अनि कुनै व्यक्तिले स्वीकृति दिएपछि मात्र production मा प्रवर्द्धन गरिन्छ। तपाईंले प्रतिलिपि गरेर तयार पार्न मिल्ने दुईवटा GitHub Actions workflow, आफ्नो ल्यापटपमा फेरि चलाउन मिल्ने smoke-test फाइल, एउटा सानो मूल्याङ्कन, र rollback runbook पाउनुहुन्छ।

> **स्थिति:** १० डिसेम्बर २०२६ मा जाँच गरिएको। `azd ai eval` कमाण्ड (एक्सटेन्सन `azure.ai.evaluations` 1.0.0-beta.2) र `microsoft/ai-agent-evals` GitHub Action **बिटा**, र Learn CI को केही अंश/CD सम्बन्धी होस्ट गरिएका एजेन्टका मार्गदर्शनलाई **(पूर्वावलोकन)**. भनी चिनाइएको छ। कमाण्ड र आउटपुट परिवर्तन हुन सक्छन्। Learn का पृष्ठहरू [स्रोतहरू](#sources).

> **के प्रमाणित गरिएको छ:** अफलाइन परीक्षणहरूले `tests/test_agent_cicd.py` र `actionlint` दुवै workflow टेम्प्लेट जाँच्छन्। Workflow ले चलाउने कमाण्डहरू azd 1.40.2 र `azure.ai.agents` 1.3.1. **Microsoft Foundry को परीक्षणका लागि बनाइएको अस्थायी परियोजनामा हातैले फेरि चलाइएका थिए। GitHub-hosted workflow चलाइएको थिएन, र `azd pipeline config` चलाइएको थिएन.** पूरा सूची [के प्रमाणित गरिएको छ](#what-is-validated).

## सिकाइका उद्देश्यहरू

यो पाठपछि तपाईंले यी काम गर्न सक्नुहुन्छ:

- एजेन्ट डेलिभर गर्नु र साधारण एप डेलिभर गर्नुबीचको भिन्नता व्याख्या गर्नुहोस्।
- पासवर्डरहित GitHub-to-Azure साइन-इन सेट अप गर्नुहोस् (OIDC)र त्यसले वास्तवमा के `azd pipeline config` बनाउँछ भन्ने ठ्याक्कै बुझ्नुहोस्।
- मूल्याङ्कन पास दरका आधारमा pull request हरूलाई रोक्नुहोस् `azd ai eval`.
- स्टेजिङमा डिप्लोय गर्नुहोस्, smoke test गर्नुहोस्, र अप्रशिक्षित संस्करणमा ट्राफिक नपठाई स्वीकृतिपछि production मा प्रवर्द्धन गर्नुहोस्।
- Endpoint लाई पहिलेबाटै सफल भएको संस्करणतर्फ फर्काएर rollback गर्नुहोस्।
- Pipeline लाई सस्तो राख्नुहोस्, fork pull request का लागि सुरक्षित बनाउनुहोस्, र supply-chain आक्रमणविरुद्ध बलियो बनाउनुहोस्।

## पूर्वापेक्षाहरू

| तपाईंलाई यी कुराहरू चाहिन्छ | किन |
| --- | --- |
| पाठ ४ को होस्ट गरिएको एजेन्ट, कम्तीमा एक पटक डिप्लोय गरिएको | Pipeline ले डिप्लोय गर्छ `lesson-4-agentdeployment/hosted-agent`. |
| [पाठ ३ का](../lesson-3-agent-evals/README.md) (मूल्याङ्कनहरू) | यो गेटले judge-scored evaluator को अवधारणा पुनःप्रयोग गर्छ। |
| तपाईंले प्रशासन गर्न सक्ने GitHub repository, environments सहित | Environments मा स्वीकृति र प्रत्येक चरणका variable राखिन्छन्। GitHub Free योजनामा environments सार्वजनिक repository का लागि मात्र उपलब्ध छन्। |
| Azure Developer CLI (`azd`) 1.40.2 वा सोभन्दा पछिको | टेम्प्लेटहरूले 1.40.2 निर्दिष्ट गर्छन्। |
| तपाईंलाई `azure.ai.agents` एक्सटेन्सन (1.3.1) | यसबाट स्थापना गर्नुहोस् `azd extension install azure.ai.agents --version 1.3.1`. |
| तपाईंलाई `azure.ai.evaluations` एक्सटेन्सन (**बिटा**, 1.0.0-beta.2) | यसबाट स्थापना गर्नुहोस् `azd extension install azure.ai.evaluations --version 1.0.0-beta.2`। `microsoft.foundry` एक्सटेन्सन प्याकेजमा यो समावेश छैन, त्यसैले यसलाई छुट्टै स्थापना गर्नुहोस्। |
| Python 3.13 | पाठ ४ को एजेन्टका परीक्षणहरू CI मा 3.13 मा चल्छन्। |
| GitHub CLI (`gh`) | Variable सेट गर्छ र action pin हरू प्रमाणित गर्छ। |
| `jq` र `yq` (वैकल्पिक) | आफ्नो मेसिनमा workflow का चरणहरू फेरि चलाउनुहोस्। टेम्प्लेटहरूले GitHub-hosted runner मा पहिल्यै भएका प्रतिलिपिहरू प्रयोग गर्छन्। |
| Microsoft Entra app registration बनाउन र Foundry परियोजनामा भूमिका तोक्न पाउने अनुमति | OIDC का लागि pipeline को पहिचान चाहिन्छ। तपाईंले गर्न नसक्ने भए प्रशासकलाई अनुरोध गर्नुहोस्। |

टेम्प्लेटहरूले model deployment को नाम `MODEL_DEPLOYMENT` variable बाट पढ्छन्, र पाठ्यक्रमले chat का लागि `gpt-5.1` र मूल्याङ्कन judge का लागि प्रयोग गर्छ। Model हरू प्रकाशित तालिकाअनुसार सेवा निवृत्त हुन्छन्, त्यसैले pipeline का लागि deployment छान्नुअघि [model सेवा-निवृत्ति तालिका](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) जाँच्नुहोस्, खासगरी त्यो महिनौँ चल्ने हो भने।

## एजेन्ट डेलिभरी र एप डेलिभरीबीचको भिन्नता

एजेन्ट pipeline मा पनि अन्य pipeline जस्तै चरणहरू हुन्छन्: build, test, deploy, release। फरक के हो भने प्रत्येक चरणले के सुनिश्चित गर्न सक्छ भन्ने हो।

| चासोको विषय | साधारण एपको pipeline | एजेन्टको pipeline |
| --- | --- | --- |
| परीक्षण पास हुनुको अर्थ | उही इनपुट, उही आउटपुट। तपाईं समानता जाँच्नुहुन्छ। | उही prompt ले हरेक पटक फरक शब्दावली पाउँछ। **Smoke case हरू** एजेन्ट चलिरहेको र आफ्नो दायराभित्र रहेको प्रमाणित गर्न, ठूलो अर्थमा मिल्ने तथा अक्षरको ठूलो-सानो रूप नहेर्ने अंश जाँच्छन्। एउटा **मूल्याङ्कनले** गुणस्तरको अङ्क दिन्छ: judge model ले dataset का उत्तरलाई अङ्क दिन्छ, र गेट सबै जाँच हरियो हुनु होइन, पास दर हो। |
| Commit नगर्दा के परिवर्तन हुन्छ | लगभग केही हुँदैन: dependency हरू लक गरिएका हुन्छन्। | Model deployment (संस्करणहरू सेवा-निवृत्त हुन्छन्, quota सर्छ), tool endpoint र vector store को सामग्री परिवर्तन हुन्छ। उही commit ले अर्को हप्ता फरक व्यवहार गर्न सक्छ, त्यसैले तालिकाअनुसार पनि जाँचहरू चलाउनुहोस् ([पाठ १२](../lesson-12-production-monitoring/README.md)). |
| डिप्लोय र रिलिज | डिप्लोय नै रिलिज हो। | `azd deploy` ले नयाँ, अपरिवर्तनीय एजेन्ट **संस्करण**. बनाउँछ। कुनै संस्करण pin नगरेसम्म एजेन्टको endpoint ले सबैभन्दा नयाँ संस्करण सेवा गर्छ। रिलिज भनेको routing परिवर्तन हो, त्यसैले पहिले production pin गर्नुहोस्। |
| Rollback | पुरानो build पुनःडिप्लोय गर्नुहोस्। | Endpoint लाई पुरानो संस्करणतर्फ फर्काउनुहोस्। संस्करणहरू नमेटेसम्म रहन्छन्, र संस्करण नम्बरहरू कहिल्यै पुनःप्रयोग हुँदैनन्। |
| पहिचानहरू | एउटै deployment पहिचान। | Pipeline को पहिचानले deploy गर्छ। प्रत्येक एजेन्टको आफ्नै पहिचानले रनटाइममा model र tool बोलाउँछ। प्रत्येकलाई चाहिने भूमिका मात्र दिनुहोस्। |
| Environments | प्रायः धेरै slot भएको एउटै app। | Learn ले प्रत्येक environment का लागि छुट्टै Foundry परियोजना सिफारिस गर्छ। |
| परीक्षण चलाउँदाको लागत | CPU मिनेट। | Model token पनि। यस पाठको replay मा पाँच-पङ्क्तिको मूल्याङ्कनले करिब १० देखि १२ हजार judge token प्रयोग गर्‍यो र करिब एक मिनेट लाग्यो। |

## यस पाठमा के छ

| मार्ग | यसमा के छ |
| --- | --- |
| `workflows/deploy-hosted-agent.yml` | Push गर्दा `main`: build र test, staging मा deploy, smoke test, त्यसपछि स्वीकृतिपछि production मा प्रवर्द्धन। |
| `workflows/evaluate-agent.yml` | Pull request gate: सबैका लागि अफलाइन जाँच, एउटै repository का pull request का लागि लाइभ मूल्याङ्कन। |
| `smoke-cases.json` | पाठ्यक्रमको smoke workflow ले प्रयोग गर्ने ढाँचाका पाँचवटा फेरि चलाउन मिल्ने smoke case। |
| `evals/azure.eval.yaml`, `evals/dataset.jsonl` | मूल्याङ्कनको परिभाषा र यसको पाँच-पङ्क्तिको dataset। |
| `evals/evidence.jq` | अनुमतिसूचीबाट प्रमाण सामग्री बनाउँछ, त्यसैले एजेन्टका उत्तरहरू run बाहिर जाँदैनन्। |
| `rollback.md` | Rollback runbook। |

Workflow हरू यस फोल्डरमा छन्, `.github/workflows/`मा होइन, त्यसैले पाठ्यक्रमको repository मा कहिल्यै चल्दैनन्। प्रयोग गर्न आफ्नै repository मा प्रतिलिपि गर्नुहोस् ([चरण ५](#step-5-copy-and-adapt-the-templates)).

## Pipeline को एक झलक

```text
pull request ──> offline-checks ──> live-eval ───────────────────────────> merge
                  tests, JSON,       temporary agent + evaluation,
                  dataset size       gate at a pass rate of 0.8, cleanup

push to main ──> build-test ──> deploy-staging ──> promote-production
                  no Azure       smoke test         approval, pin, deploy candidate,
                                                    smoke test, promote, verify
```

| गेट | कहाँ | Pipeline कहिले रोकिन्छ |
| --- | --- | --- |
| Unit test | `build-test`, `offline-checks` | कुनै एजेन्ट परीक्षण असफल भएमा, वा एजेन्टमा परीक्षण नै नभएमा। |
| `azd ai agent doctor --local-only` | `build-test` | परियोजना परिभाषा वा प्याकेजिङ फाइल बिग्रिएको भएमा। Azure मा साइन-इन हुँदैन। |
| Smoke case | `deploy-staging`, `promote-production` | डिप्लोय गरिएको संस्करणले जवाफ नदिएमा वा आफ्नो भूमिकाको दायराबाहिर गएमा। |
| मूल्याङ्कन पास दर | `live-eval` | ८० प्रतिशतभन्दा कम पङ्क्ति पास भएमा। |
| Environment स्वीकृति | `evaluation`, `production` | आवश्यक समीक्षकले स्वीकृति नदिएको भएमा। |
| सेवा गरिएको संस्करण जाँच | `promote-production` | Endpoint ले भर्खरै प्रवर्द्धन गरिएको संस्करण सेवा नगरेमा। |

## चरण १: आफ्नो मेसिनमा जाँचहरू चलाउनुहोस्

चाल्ने कुरा चलाउनुहोस् `build-test` job ले चलाउँछ, ताकि pipeline असफल हुँदा तपाईंलाई अचम्म नहोस्।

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

त्यसपछि अफलाइन परियोजना जाँच चलाउनुहोस्। यसका लागि साइन-इन चाहिँदैन: Foundry परियोजनाको ठाउँमा अस्थायी मानहरू प्रयोग गरिन्छ।

```bash
azd env new offline --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT https://offline.invalid/api/projects/sample
azd env set MODEL_DEPLOYMENT offline-model
azd env set VECTOR_STORE_ID vs_offline
azd ai agent doctor --local-only --no-prompt
```

कमाण्डले कम्तीमा एउटा जाँच पास भयो र कुनै पनि असफल भएन भने 0, कुनै जाँच असफल भए 1, र सबै जाँच छोडिए भने 2 फर्काउँछ। `azd env new` ले नयाँ environment लाई पूर्वनिर्धारित बनाउँछ, त्यसैले काम सकिएपछि `.azure/offline` फोल्डर मेटाउनुहोस् र `azd env select <your-environment>` चलाएर आफ्नैमा फर्कनुहोस्।

## चरण २: Smoke case फेरि चलाउनुहोस्

`smoke-cases.json` को संरचना पाठ्यक्रमको smoke workflow ले प्रयोग गर्ने फाइलजस्तै छ। प्रत्येक case ले एजेन्टको Responses endpoint मा prompt पठाउँछ र जवाफ जाँच्छ:

| जाँच | अर्थ |
| --- | --- |
| `status` | HTTP स्थिति मिल्नैपर्छ। |
| `contains_any` | कम्तीमा एउटा शब्द देखिनैपर्छ। |
| `contains_all` | सबै शब्द देखिनैपर्छ। |
| `contains_none` | कुनै पनि शब्द देखिनु हुँदैन। |

मिलान गर्दा ठूला-साना अक्षरको भिन्नता हेरिँदैन, त्यसैले एजेन्टले उत्तरलाई फरक शब्दमा भने पनि चल्छ। `save_response_id_as` र `use_previous_response_id` दुई संवादलाई शृङ्खलाबद्ध गर्छ, जुन `threading-turn-2` ले एजेन्टले तपाईंले भनेको कुरा सम्झेको छ कि छैन जाँच्ने तरिका हो।

Smoke case थोरै र सस्ता राख्नुहोस्। तिनले एजेन्ट चलिरहेको र आफ्नो दायराभित्र रहेको प्रमाणित गर्छन्। मूल्याङ्कनले गुणस्तर जाँच्छ।

Pipeline ले यी case हरू `JFolberth/ai-smoketest` action बाट चलाउँछ। उही commit मा pin गरिएको उही runner script आफ्नो ल्यापटपबाट पनि चलाउन सक्नुहुन्छ। पहिले एजेन्ट डिप्लोय गर्नुहोस् र त्यसले बनाएको संस्करण पढ्नुहोस्:

```bash
cd lesson-4-agentdeployment/hosted-agent
azd deploy --no-prompt
azd ai agent show dev-onboarding -o json
```

यो `show` आउटपुटमा ID हुन्छन्, त्यसैले चाहिएका field मात्र पढ्नुहोस्: `name`, `version` र `status`.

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

लाई `--agent-version 1` ले देखाएको संस्करणले बदल्नुहोस्। Endpoint ले सेवा गर्ने संस्करण परीक्षण गर्न flag नराख्नुहोस्। `show` लाई `FOUNDRY_PROJECT_ENDPOINT` मा सेट गर्नुहोस् `https://<your-account>.services.ai.azure.com/api/projects/<your-project>`। काम सकिएपछि `smoke-tests.py` मेटाउनुहोस्। यो डाउनलोड गरिएको प्रतिलिपि हो, पाठको भाग होइन।

## चरण ३: GitHub लाई गोप्य कुञ्जीबिना Azure मा साइन-इन गर्न दिनुहोस्

OpenID Connect (OIDC) ले workflow लाई अल्पकालीन GitHub token साटेर Azure token लिन दिन्छ। तपाईंले पासवर्ड भण्डारण गर्नुपर्दैन। Azure ले एउटा **फेडरेटेड प्रमाण-पत्र** लाई विश्वास गर्छ, जसले भन्छ: यो repository र यो subject का token लाई यस app का रूपमा काम गर्न अनुमति छ। `azure/login` action ले token साट्छ। `azd config set auth.useAzCliAuth true` त्यसपछि azd लाई त्यही Azure CLI session पुनःप्रयोग गर्न लगाउँछ।

पहिचान बनाउने दुई तरिका छन्:

| | `azd pipeline config` | म्यानुअल (portal वा `az`) |
| --- | --- | --- |
| प्रयास | एउटा अन्तरक्रियात्मक कमाण्ड। | थप चरणहरू। |
| भूमिकाहरू | पूर्वनिर्धारित रूपमा Contributor र User Access Administrator दिन्छ। `--principal-role` ले भूमिकाहरू परिवर्तन गर्छ। | Learn ले सूचीकृत गरेका भूमिकाहरू तपाईंले दिनुहुन्छ: **Foundry User** र **Contributor** Foundry परियोजनामा। |
| फेडरेटेड प्रमाण-पत्रहरू | केवल branch र pull request का subject। | Environment सहित, तपाईंले प्रयोग गर्ने प्रत्येक subject का लागि एउटा। |
| Variable | repository variable लेख्छ। | तपाईं आफैँ लेख्नुहुन्छ। |
| उपयुक्त | sandbox subscription मा सिक्नका लागि। | साझा र production subscription का लागि। |

### के `azd pipeline config` गर्छ

`azd pipeline config` अन्तरक्रियात्मक छ। यसलाई `--no-prompt`सँग चलाउन सकिँदैन, CI मा azd ले आफैँ no-prompt mode चालू गरे पनि। यसले तपाईंको tenant परिवर्तन गर्ने भएकाले, यो पाठले **गरेन** । तलको विवरण कमाण्डको help र azd 1.40.2 को source बाट लिइएको हो।

```bash
azd pipeline config
```

कमाण्डले:

1. बनाउँछ वा पुनःप्रयोग गर्छ (`--principal-id`, `--principal-name`), Microsoft Entra app registration र service principal।
2. यसलाई भूमिका प्रदान गर्छ। पूर्वनिर्धारित रूपमा तपाईंको subscription मा Contributor र User Access Administrator दिन्छ, जुन deployment pipeline लाई आवश्यकताभन्दा धेरै हो।
3. issuer `https://token.actions.githubusercontent.com` र audience `api://AzureADTokenExchange`भएका फेडरेटेड प्रमाण-पत्र थप्छ। Subject हरू `repo:<owner>/<repo>:pull_request`छन्, तपाईंको हालको branch, र `main`.
4. repository **variable**, सेट गर्छ, secret होइन: `AZURE_ENV_NAME`, `AZURE_LOCATION`, `AZURE_SUBSCRIPTION_ID`, `AZURE_TENANT_ID` र `AZURE_CLIENT_ID`। यी ID credential होइनन्। Secret केवल `pipeline.secrets` बाट `azure.yaml`.
5. सुरुआती `.github/workflows/azure-dev.yml` थप्छ `id-token: write`जब तपाईंको repository मा कुनै छैन। यो pin गरिएको छैन र यसको शीर्ष तहमा छ, त्यसैले यस पाठका टेम्प्लेट प्रयोग गर्नुहोस्।

यसले **बनाउँदैन** GitHub वातावरणहरूका लागि फेडरेटेड प्रमाणपत्रहरू। यदि तपाईंले पुरानो azd प्रयोग गर्नुभएको थियो र तपाईंका Bicep वा Terraform प्यारामिटरहरूमा उद्धरण चिह्न, ब्याकस्ल्यास वा नयाँ पङ्क्ति छन् भने, azd 1.40.2 मा अपग्रेड गरेपछि फेरि चलाउनुहोस्, किनकि यो संस्करणले ती मानहरू भण्डारण गर्ने तरिका परिवर्तन गरेको छ (रिलिज नोटहरू [स्रोतहरू](#sources)).

प्रयोग नगर्नुहोस् `--auth-type client-credentials` यो पाइपलाइनका लागि। यसले लामो समयसम्म मान्य रहने गोप्य कुञ्जी बनाउँछ, जबकि OIDC ले ठ्याक्कै त्यही कुरा टार्छ।

### वातावरणका प्रमाणपत्रहरू थप्नुहोस्

घोषणा गर्ने कामले `environment:` OIDC विषय प्राप्त गर्छ `repo:<owner>/<repo>:environment:<name>`। टेम्प्लेटमा रहेका तीनवटै वातावरणका लागि आफ्नै फेडरेटेड प्रमाणपत्र चाहिन्छ:

| काम | वातावरण | विषय |
| --- | --- | --- |
| `live-eval` | `evaluation` | `repo:<owner>/<repo>:environment:evaluation` |
| `deploy-staging` | `staging` | `repo:<owner>/<repo>:environment:staging` |
| `promote-production` | `production` | `repo:<owner>/<repo>:environment:production` |

यसलाई यस रूपमा सुरक्षित गर्नुहोस् `credential-production.json`, त्यसपछि आफ्नै नाम र विषय राखेर बाँकी दुईका लागि पनि दोहोर्याउनुहोस्। पाठका लागि यो चरण चलाइएको थिएन:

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

त्यसपछि कोड परिनियोजनका लागि Learn ले सूचीबद्ध गरेका भूमिकाहरू पहिचानलाई दिनुहोस्, **Foundry User** र **Contributor**, लक्ष्य Foundry परियोजनामा। भूमिका परियोजनामै तोक्नुहोस्, सदस्यतामा होइन। कन्टेनर परिनियोजनका लागि थप Azure Container Registry भूमिकाहरू चाहिन्छ। उत्पादनका लागि छुट्टै Foundry परियोजना र सम्भव भए छुट्टै पहिचान प्रयोग गर्नुहोस्।

## चरण ४: वातावरण र चरहरू सिर्जना गर्नुहोस्

वातावरणहरू सिर्जना गर्नुहोस् **सेटिङहरू** > **वातावरणहरू**:

| वातावरण | प्रयोग गर्ने | सुरक्षा |
| --- | --- | --- |
| `evaluation` | पुल अनुरोधको प्रत्यक्ष मूल्याङ्कन | अनिवार्य समीक्षकहरू। सोही रिपोजिटरीको पुल अनुरोधले कार्यप्रवाह फाइल सम्पादन गर्न सक्छ, त्यसैले यो स्वीकृतिले समीक्षा नगरिएको कोडलाई Azure सम्म पुग्नबाट रोक्छ। |
| `staging` | स्टेजिङमा परिनियोजन गर्नुहोस् | परिनियोजन शाखाहरू: `main` मात्र। |
| `production` | उत्पादनमा प्रवर्द्धन गर्नुहोस् | अनिवार्य समीक्षकहरू (छ जनासम्म), **आफैँले समीक्षा गर्न रोक्नुहोस्**, परिनियोजन शाखाहरू: `main` मात्र। |

कामको `environment:` ले कुन वातावरणका चर र गोप्य मानहरू पढ्ने भन्ने निर्धारण गर्छ, र वातावरणका गोप्य मानहरू स्वीकृति पूरा भएपछि मात्र काममा उपलब्ध हुन्छन्। त्यसैले टेम्प्लेटहरूले प्रत्येक वातावरणबाट Foundry मानहरू पढ्छन्। एउटा अपवाद `AGENT_EVAL_ENABLED`हो: `live-eval` कामको `if:` लाई वातावरण थाहा हुनुभन्दा अघि नै मूल्याङ्कन गरिन्छ, त्यसैले त्यो स्विच **रिपोजिटरी** चर हुनुपर्छ।

यी चरहरू थप्नुहोस् **प्रत्येक** वातावरणमा, र त्यस वातावरणकै मानहरू राख्नुहोस्। प्रयोग गर्नुहोस् `gh variable set` वा सेटिङ्स पृष्ठ:

| नाम | मान |
| --- | --- |
| `AZURE_CLIENT_ID` | एप दर्ताको अनुप्रयोग (क्लाइन्ट) आईडी। |
| `AZURE_TENANT_ID` | तपाईंको Entra टेनेन्ट आईडी। |
| `AZURE_SUBSCRIPTION_ID` | Foundry परियोजना रहेको सदस्यता। |
| `AZURE_LOCATION` | परियोजनाको क्षेत्र, उदाहरणका लागि `swedencentral`. |
| `FOUNDRY_PROJECT_ENDPOINT` | `https://<your-account>.services.ai.azure.com/api/projects/<your-project>` |
| `AZURE_AI_PROJECT_ID` | परियोजनाको Azure स्रोत आईडी, `/subscriptions/<id>/resourceGroups/<group>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>`. |
| `MODEL_DEPLOYMENT` | त्यस परियोजनामा रहेको मोडेल परिनियोजनको नाम, उदाहरणका लागि `gpt-5.1`. |
| `VECTOR_STORE_ID` | Lesson 4 एजेन्टले खोज्ने भेक्टर स्टोर। |

```bash
gh variable set FOUNDRY_PROJECT_ENDPOINT --env staging --body "https://<your-account>.services.ai.azure.com/api/projects/<your-project>"
gh variable set MODEL_DEPLOYMENT --env staging --body "gpt-5.1"
```

त्यसपछि प्रत्यक्ष मूल्याङ्कन खोल्नुहोस्। यो रिपोजिटरी चर सेट नगरेसम्म बन्द रहन्छ:

```bash
gh variable set AGENT_EVAL_ENABLED --body "true"
```

### गोप्य मान वा चर?

| मान | यस रूपमा भण्डारण गर्नुहोस् | किन |
| --- | --- | --- |
| क्लाइन्ट, टेनेन्ट र सदस्यता आईडीहरू | चर (वा तपाईंको संस्थाले रुचाएमा वातावरणको गोप्य मान) | तिनले पहिचान जनाउँछन्। ती प्रमाणपत्र होइनन्: कसले साइन इन गर्न सक्छ भन्ने फेडरेटेड प्रमाणपत्रको विषयले निर्धारण गर्छ। टेम्प्लेटहरूले पढ्छन् `secrets.X || vars.X`त्यसैले जुन प्रयोग गरे पनि हुन्छ। |
| Foundry एन्डपोइन्ट, परियोजना आईडी, मोडेलको नाम | चर | कन्फिगरेसन। |
| पासवर्ड, कुञ्जी, क्लाइन्ट गोप्य मानहरू | कतै पनि होइन। | OIDC ले तिनलाई हटाउँछ। तपाईंले कुनै गोप्य मान थप्नुभयो भने, त्यसलाई वातावरणको गोप्य मानका रूपमा भण्डारण गर्नुहोस् र कहिल्यै प्रिन्ट नगर्नुहोस्। |

## चरण ५: टेम्प्लेटहरू प्रतिलिपि गरी अनुकूलन गर्नुहोस्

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

पुश गर्नुअघि यी परिवर्तन गर्नुहोस्:

| स्थान | के |
| --- | --- |
| `env:` प्रत्येक फाइलको माथि | `AGENT_DIR`, `SERVICE` (सेवा नाम `azure.yaml`), `SMOKE_CASES`र निश्चित गरिएका संस्करणहरू। |
| `paths:` फिल्टरहरू | फिल्टरहरूले पढ्न सक्दैनन् `env`, त्यसैले शाब्दिक पथहरू पनि परिवर्तन गर्नुहोस्। |
| `PASS_RATE`, `MAX_ROWS` | गेटको सीमा र डेटासेटको आकार सीमा `evaluate-agent.yml`. |
| `evals/azure.eval.yaml` | `target.name` र तपाईंको आफ्नै डेटासेट। |

टेम्प्लेटका प्रत्येक कार्य पूरा कमिट SHA मा निश्चित गरिएको छ, र त्यसको पछाडि टिप्पणीमा संस्करण दिइएको छ। प्रत्येक निश्चितिकरण आफैँ जाँच्नुहोस्। यो आदेशले ट्यागले जनाउने कमिट प्रिन्ट गर्छ:

```bash
gh api repos/actions/checkout/commits/v7.0.1 --jq .sha
```

का लागि `actions/checkout` मा `v7.0.1` यसले प्रिन्ट गर्छ `3d3c42e5aac5ba805825da76410c181273ba90b1`, जुन टेम्प्लेटमा भएको मान हो।

## परिनियोजन कार्यप्रवाह कसरी काम गर्छ

`deploy-hosted-agent.yml` एजेन्ट, स्मोक परीक्षणका केसहरू वा कार्यप्रवाहमा परिवर्तन गर्ने पुशमा चल्छ `main` र मागअनुसार पनि। यसको शीर्ष-स्तरका `permissions` खाली छन्। प्रत्येक कामले आफूलाई चाहिने कुरा मात्र माग्छ, र परिनियोजन गर्ने दुई कामले मात्र पाउँछन् `id-token: write`.

### निर्माण र परीक्षण

`build-test` लाई Azure पहुँच हुँदैन। यसले एजेन्टका निर्भरताहरू स्थापना गर्छ, यसको एकाइ परीक्षण चलाउँछ (र कुनै परीक्षण नभए असफल हुन्छ, किनकि परीक्षण नभएको पाइपलाइनले केही पनि जाँच्दैन), प्रमाणीकरण गर्छ `smoke-cases.json` सँग `jq`, त्यसपछि चलाउँछ `azd ai agent doctor --local-only` नमुना मानहरूसँग।

### स्टेजिङमा परिनियोजन गर्नुहोस्

`deploy-staging` मा चल्छ `staging` वातावरण, एक पटकमा एउटा (`cancel-in-progress: false`, त्यसैले नयाँ रनले परिनियोजनलाई बीचमै काट्नुको सट्टा पर्खन्छ)। यसले OIDC प्रयोग गरेर साइन इन गर्छ, त्यसपछि:

```bash
azd config set auth.useAzCliAuth true
azd env new staging --subscription "$AZURE_SUBSCRIPTION_ID" --location "$AZURE_LOCATION" --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT "$FOUNDRY_PROJECT_ENDPOINT"
azd deploy --no-prompt
azd ai agent show "$SERVICE" -o json
```

`azd env new` नयाँ रनरमा चल्छ, त्यसैले कार्यप्रवाहले एजेन्टका सबै मानहरू सेट गर्छ `azure.yaml` लाई चाहिन्छ: टेनेन्ट, परियोजना एन्डपोइन्ट र आईडी, मोडेल परिनियोजन, र भेक्टर स्टोर। कार्यप्रवाहले `show` को मुनि रहेको फाइलमा आउटपुट लेख्छ `$RUNNER_TEMP` र संस्करण तथा स्थिति मात्र प्रिन्ट गर्छ। स्थिति हुनुपर्छ `active`। त्यसपछि स्मोक परीक्षणका केसहरू ठ्याक्कै त्यही संस्करणमा चल्छन्।

परिनियोजन गर्नुअघि, कार्यप्रवाहले यो सुनिश्चित गर्छ कि `azure.yaml` एजेन्टको `.agentignore`मा सूचीबद्ध छ। azd ले प्याकेज गर्छ `azure.yaml` तपाईंले बहिष्कृत नगरेसम्म कोडसँगै, र उत्पादनको कामले सम्पादन गर्छ `azure.yaml` रनरको कार्यक्षेत्रमा। बहिष्करण नगरेमा, रुटिङ परिवर्तनले प्याकेज बदल्ने र नयाँ संस्करण बनाउने थियो।

### उत्पादनमा प्रवर्द्धन गर्नुहोस्

`promote-production` समीक्षकको प्रतीक्षा गर्छ। समीक्षकले पुश भएको केही घण्टापछि स्वीकृति दिन सक्छ, त्यसैले काम सुरु हुँदा एउटा सुरक्षा जाँच हुन्छ: यदि `main` यस रनले बनाएको कमिटभन्दा नयाँ कमिट छ भने, यो रोकिन्छ। त्यसको सट्टा नयाँ रन स्वीकृत गर्नुहोस्। त्यसपछि:

1. **उत्पादनले अहिले सेवा दिइरहेको संस्करण पत्ता लगाउनुहोस्.** नयाँ रनरमा एजेन्टको azd अवस्था हुँदैन, त्यसैले कामले एन्डपोइन्टले सेवा दिइरहेको संस्करण पत्ता लगाउन Foundry REST API लाई सोध्छ। 404 को अर्थ यो पहिलो रिलिज हो।
2. **उत्पादनलाई त्यो संस्करणमा निश्चित गर्नुहोस्.** संस्करण चयनकर्ताले अन्यथा नभनेसम्म एन्डपोइन्टले सबैभन्दा नयाँ संस्करण पछ्याउँछ, र `azd deploy` चयनकर्ता लागू गर्छ `azure.yaml`। त्यसैले कामले हालको संस्करणका लागि १०० प्रतिशतको नियम लेख्छ `azure.yaml`मा, त्यसपछि चलाउँछ `azd ai agent endpoint update "$SERVICE" --force --no-prompt` र नतिजा जाँच्छ `azd ai agent endpoint show "$SERVICE" -o json`। नयाँ संस्करण सिर्जना हुँदैन।
3. **उम्मेदवार परिनियोजन गर्नुहोस्.** `azd deploy --no-prompt` नयाँ संस्करण सिर्जना गर्छ। उत्पादनले अझै निश्चित गरिएको संस्करण नै सेवा गर्छ।
4. **उम्मेदवारको स्मोक परीक्षण गर्नुहोस्** संस्करणमा निश्चित गरिएको सत्रमार्फत। गणना चलिरहँदा निश्चित गरिएको सत्र उम्मेदवारमै रहन्छ। निष्क्रिय समयसीमा बितेपछि (पूर्वनिर्धारित रूपमा १५ मिनेट) यो एन्डपोइन्टको संस्करणमा फर्कन्छ।
5. **प्रवर्द्धन गर्नुहोस्.** उम्मेदवारका लागि १०० प्रतिशतको नियम लेख्नुहोस् र चलाउनुहोस् `endpoint update` फेरि।
6. **पुष्टि गर्नुहोस्.** सत्रबिनाको नयाँ अनुरोध प्रवर्द्धित संस्करणबाटै आउनुपर्छ। प्रतिक्रियाले संस्करण यहाँ देखाउँछ `agent_reference.version`.
7. **क्लाइन्टहरूले देख्ने गरी फेरि स्मोक परीक्षण गर्नुहोस्**, संस्करणबिना।
8. **असफलतामा उल्टाउनुहोस्.** प्रवर्द्धनपछि कुनै पनि चरण असफल भएमा, कामले अघिल्लो संस्करणलाई फेरि निश्चित गर्छ। यसले उम्मेदवारलाई कहिल्यै मेटाउँदैन। हेर्नुहोस् [rollback.md](rollback.md).

तीनवटा कुरा महत्त्वपूर्ण छन्, र यस पाठको पुनःचलाइमा ती प्रत्येक देखिए:

- चयनकर्ता शाब्दिक मान हो। azd ले विस्तार गर्दैन `${VAR}` भित्रको `agentEndpoint`, त्यसैले कामले रनरको कार्यक्षेत्रमा फाइल सम्पादन गर्छ। त्यो सम्पादन कहिल्यै कमिट गरिँदैन।
- चयनकर्ताले १०० प्रतिशतमा एउटा मात्र नियम स्वीकार गर्छ। दुई नियममा विभाजन गर्दा HTTP 400 त्रुटि आयो, त्यसैले टेम्प्लेटहरूले सबै ट्राफिक एउटै संस्करणमा पठाउँछन्।
- पहिलो रिलिजलाई गेट गर्न सकिँदैन। निश्चित गर्न कुनै संस्करण हुँदैन, र पूर्वनिर्धारित चयनकर्ताले सबैभन्दा नयाँ संस्करण सेवा गर्छ। स्वीकृति र स्टेजिङको स्मोक परीक्षणले अझै त्यसको सुरक्षा गर्छ।

## चरण ६: मूल्याङ्कनका आधारमा पुल अनुरोधहरू जाँच्नुहोस्

`evaluate-agent.yml` मा दुईवटा काम छन्।

**`offline-checks`** सबै पुल अनुरोधमा चल्छ, फोर्कहरूमा समेत। यसले एजेन्टका परीक्षण चलाउँछ, स्मोक परीक्षणका केसहरू प्रमाणीकरण गर्छ, मूल्याङ्कन परिभाषामा एउटा एजेन्ट लक्ष्य र कम्तीमा एउटा मूल्याङ्कनकर्ता छ कि जाँच्छ, र डेटासेट खाली भए, कुनै पङ्क्तिमा `query`नभए, वा `MAX_ROWS` भन्दा बढी पङ्क्ति भए असफल हुन्छ। यसले कुनै टोकन खर्च गर्दैन।

**`live-eval`** यी सबै सर्त पूरा हुँदा मात्र चल्छ: रिपोजिटरी चर `AGENT_EVAL_ENABLED` हो `true`, पुल अनुरोध सोही रिपोजिटरीबाट आएको हो, ड्राफ्ट होइन, र लेखक Dependabot होइन। फोर्क र Dependabot का पुल अनुरोधले कुनै गोप्य मान वा OIDC टोकन पाउँदैनन्, त्यसैले तिनमा यो काम चल्दैन। कामले:

1. पुल अनुरोधको कोडलाई रूपमा परिनियोजन गर्छ **अस्थायी एजेन्ट** नाम दिएको `<agent>-pr<number>-<run id>`, रनरको प्रतिलिपिमा सेवाको नयाँ नाम राखेर `azure.yaml`। प्रत्येक पुल अनुरोधले आफ्नै कोड परीक्षण गर्छ र वास्तविक एजेन्टलाई कहिल्यै छोँदैन।
2. अस्थायी एजेन्टको स्मोक परीक्षण गर्छ। पाँचवटा कम लागतका अनुरोधले मूल्याङ्कनमा निर्णायकका टोकन खर्च हुनुअघि परिनियोजन ठीकसँग चल्छ भन्ने प्रमाणित गर्छन्।
3. रनका लागि अद्वितीय नाममा मूल्याङ्कन दर्ता गर्छ, सुरु गर्छ र पर्खन्छ:

   ```bash
   azd ai eval create "$EVAL_NAME" --from-file azure.eval.yaml --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run start --eval "$EVAL_NAME" --path azure.eval.yaml --name "$EVAL_NAME" --no-wait --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run show "$RUN_ID" --eval "$EVAL_NAME" --path azure.eval.yaml --wait --fail-on "pass-rate=0.8" --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   ```

4. एउटा **प्रमाण** कलाकृति बनाउँछ `evals/evidence.jq`, काममा सारांश तालिका लेख्छ, र गेट असफल भए जाँचलाई असफल ठहर गर्छ।
5. असफलता वा रद्द भए पनि सधैँ मूल्याङ्कन र अस्थायी एजेन्ट मेटाउँछ:

   ```bash
   azd ai eval delete "$EVAL_NAME" --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
   azd ai agent delete "$SERVICE" --force --no-prompt
   ```

### उत्तीर्ण दर कसरी काम गर्छ

`--fail-on "pass-rate=0.8"` उत्तीर्ण भएका पङ्क्तिहरूलाई कुल पङ्क्तिले भाग गर्छ। असफल, त्रुटि भएका र छोडिएका सबै पङ्क्ति रनको विरुद्धमा गनिन्छन्, त्यसैले एउटा बिग्रिएको पङ्क्तिको असर एउटा गलत उत्तरकै बराबर हुन्छ।

मा भएको परिभाषाले `evals/azure.eval.yaml` अन्तर्निर्मित `builtin.relevance` मूल्याङ्कनकर्ता प्रयोग गर्छ, जसले प्रत्येक उत्तरलाई १ देखि ५ सम्म अंक दिन्छ। कुनै पङ्क्तिको अंक मूल्याङ्कनकर्ताको सीमासम्म पुगेमा त्यो उत्तीर्ण हुन्छ; तपाईंले `initializationParameters.threshold`सेट नगरेसम्म सीमा ३ हुन्छ। पुनःचलाइले प्रति-मूल्याङ्कनकर्ता सीमा लागू हुने पुष्टि गर्‍यो। निर्णायक मोडेल यहाँबाट आउँछ `MODEL_DEPLOYMENT`, त्यसैले रनका लागि अर्को कुनै परिनियोजन चाहिँदैन।

पुनःचलाइमा दुईवटा कुराले समय लियो:

- **प्रतिक्रियालाई नक्साङ्कन गर्नुहोस् `{{sample.output_text}}`.** पूर्वनिर्धारित नक्साङ्कनले पठाउँछ `sample.output_items`, एजेन्टले होस्ट गरिएको MCP उपकरण चलाएका पङ्क्तिहरूमा यसले त्रुटि दिन्छ। त्रुटि भएका पङ्क्ति उत्तीर्ण दरविरुद्ध गनिन्छन्।
- **पहिलो रनका लागि आईडी होइन, मूल्याङ्कनको नाम प्रयोग गर्नुहोस्.** `azd ai eval run start` लाई चाहिन्छ `--eval <name>` र `--path`। नयाँ रनरको `create` ले सधैँ नयाँ मूल्याङ्कन समूह बनाउँछ, त्यसैले प्रत्येक रनको आफ्नै नाम हुन्छ र त्यो मेटाइन्छ।

### निकास कोडहरू

Learn का अनुसार गुणस्तरमा कमी र सञ्चालनसम्बन्धी असफलता दुवैमा आदेशले 1 फर्काउँछ। पुनःचलाइमा, azd 1.40.2 र `azure.ai.evaluations` 1.0.0-beta.2 ले गुणस्तरमा कमी हुँदा **2** र सञ्चालनसम्बन्धी त्रुटि हुँदा **1** फर्काए। कार्यप्रवाहले कुनै पनि शून्येतर निकास कोडलाई असफलता मान्छ, त्यसैले यो भिन्नतामा निर्भर हुँदैन। तपाईंका आफ्नै स्क्रिप्टहरूले पनि त्यसै गर्नुपर्छ।

### प्रमाणमा के समावेश हुन्छ

कच्चा निर्यातमा एजेन्टका पूरा जवाफहरू, रिपोर्टको लिङ्क र प्रयोगकर्ताको नाम हुन्छ, त्यसैले workflow ले यसलाई कहिल्यै अपलोड गर्दैन। `evals/evidence.jq` यसले अनुमति-सूचीमा भएका कुरा मात्र प्रतिलिपि गर्छ: gate सेटिङहरू, रनको स्थिति र गणनाहरू, टोकनको प्रयोग, अनि प्रत्येक पङ्क्तिका query, एजेन्टको संस्करण, evaluator, स्कोर, थ्रेसहोल्ड, लेबल र ३०० अक्षरमा काटिएको judge को कारण। कारणमा जवाफका केही शब्द उद्धृत हुन सक्छन्, त्यसैले यस artifact लाई संवेदनशील मान्नुहोस्। यो १४ दिनसम्म राखिन्छ। कच्चा फाइलहरू cleanup चरणमा मेटाइन्छन्।

### आफैँ gate चलाउनुहोस्

CI मा भरोसा गर्नुअघि, डिप्लोय गरिएको एजेन्टमा gate चलाउनुहोस्। `evals/azure.eval.yaml` लक्ष्यहरू `dev-onboarding`.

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

बाट `<run-id>` को `run start` आउटपुट लिनुहोस्। Gate को exit code लाई `--arg gate_exit`. `export.json` मा दिनुहोस्; यसमा पूरा जवाफ र रिपोर्टको लिङ्क हुन्छ, त्यसैले यसलाई git-ignore गरिएको छ। काम सकिएपछि यसलाई मेटाउनुहोस्। PowerShell मा `"$FOUNDRY_PROJECT_ENDPOINT"` लाई `$env:FOUNDRY_PROJECT_ENDPOINT` ले बदल्नुहोस् र `cd lesson-13-agent-cicd\evals`.

### विकल्पहरू (बीटा)

Learn ले `microsoft/ai-agent-evals` GitHub Action (`v3-beta`)को पनि वर्णन गर्छ, जसले एजेन्टका ID हरू `name:version`को रूपमा लिन्छ। यो **बीटा**, हो र चलायमान tag हो; यो पाठमा यसलाई चलाएर हेरिएको छैन। तपाईंले यसलाई अपनाउनुभयो भने, यहाँका अन्य action हरूजस्तै समीक्षा गरिएको commit मा pin गर्नुहोस्।

### Evals API बारे एउटा टिप्पणी

OpenAI Python SDK ले OpenAI platform को Evals API बहिष्कृत गरिएको र बन्द हुने मिति 30 November 2026 भएको सूचना देखाउँछ। यस पाठका मूल्याङ्कन रनहरू भने 10 December 2026 मा सफल भए, र त्यस दिन जाँच गरिएका `azd ai eval` तथा GitHub Action का Learn पृष्ठहरूले बहिष्करणबारे उल्लेख गर्दैनन्। यस पाठले `azd ai eval`प्रयोग गर्छ, जुन pipeline का लागि Learn ले दस्तावेज गरेको बाटो हो। यसमा आधारित केही बनाउनुअघि [स्रोतहरू](#sources) का Learn पृष्ठहरू फेरि पढ्नुहोस्, र कुनै परिवर्तन भए नभएको हेर्नुहोस्।

## शाखा सुरक्षा

लाई `main` भित्र **सेटिङहरू** > **शाखाहरू** (वा ruleset मा सुरक्षित गर्नुहोस्):

- मर्ज गर्नुअघि pull request अनिवार्य गर्नुहोस्, र Code Owners बाट स्वीकृति अनिवार्य गर्नुहोस्। `CODEOWNERS` का लागि एउटा प्रविष्टि थप्नुहोस् `.github/workflows/` ताकि workflow मा हुने परिवर्तनहरू pipeline का जिम्मेवार व्यक्तिहरूबाट समीक्षा हुनुपरोस्।
- स्थिति जाँचहरू अनिवार्य गर्नुहोस् **अफलाइन जाँचहरू** र **pull request को एजेन्टको मूल्याङ्कन गर्नुहोस्**.
- मर्ज गर्नुअघि शाखाहरू अद्यावधिक हुनुपर्ने बनाउनुहोस्।
- बलपूर्वक push गर्ने र मेटाउने कार्य रोक्नुहोस्।

आवश्यक job **छोडियो** भनेर रिपोर्ट गर्छ `Success` र मर्ज रोक्दैन। त्यसैले fork pull request, draft pull request र सेट नगरिएको `AGENT_EVAL_ENABLED` ले live gate पार गर्छ। Fork बाट योगदान गर्दा, परिवर्तन समीक्षा गर्नुहोस्, त्यसपछि शाखा आफ्नै repository मा push गर्नुहोस् ताकि pull request त्यही repository बाट आओस् र gate चलोस्। अनुपस्थित `AGENT_EVAL_ENABLED` लाई पास भएको gate होइन, बन्द गरिएको gate मान्नुहोस्।

## लागत नियन्त्रण

| उपाय | टेम्प्लेटहरूले यसलाई कसरी प्रयोग गर्छन् |
| --- | --- |
| पथ फिल्टरहरू | दुवै workflow एजेन्ट, मूल्याङ्कन, smoke case वा workflow फाइल परिवर्तन हुँदा मात्र चल्छन्। |
| Concurrency | मूल्याङ्कनले त्यही pull request को पुरानो रन रद्द गर्छ। Deploy job हरू भने पालोमा चल्छन्, त्यसैले deployment बीचमै कहिल्यै काटिँदैन। |
| छोड्ने नियमहरू | Draft pull request, fork pull request र Dependabot pull request ले कहिल्यै live job सुरु गर्दैनन्। |
| एउटा स्विच | live job बन्द नै रहन्छ, जबसम्म `AGENT_EVAL_ENABLED` चालू `true`. |
| पङ्क्ति सीमा | `MAX_ROWS` (25) ले कुनै टोकन खर्च हुनुअघि offline job असफल गराउँछ। |
| सानो डेटासेट | पाँच पङ्क्तिको मूल्याङ्कनमा करिब १० देखि १२ हजार judge टोकन लागे र ५० देखि ७५ सेकेन्ड लाग्यो। |

Judge call हरू deployment को tokens-per-minute कोटामा गनिन्छन्, त्यसैले एकैपटक दुईवटा pull request को मूल्याङ्कन गर्दा सानो deployment मा HTTP 429 आउन सक्छ। यस्तो भए CI का लागि छुट्टै deployment प्रयोग गर्नुहोस्। Cleanup चरणअघि runner बन्द भयो भने अस्थायी agent र evaluation बाँकी रहन्छन्। बेलाबेलामा बाँकी रहेका कुरा हटाउनुहोस्: agent हरूको नाम `<agent>-pr<number>-<run id>`हुन्छ, evaluation हरूको नाम `pr<number>-<run id>-<attempt>`हुन्छ। Evaluation मेटाउँदा त्यसले पढेको dataset मेटिँदैन: यस पाठका command हरू फेरि चलाएपछि, `eval-data-<timestamp>` नाम भएका र `evals/dataset.jsonl` सँग मेल खाने dataset हरू परियोजनामै बाँकी थिए, त्यसैले ती पनि हटाउनुहोस् (हेर्नुहोस् [सफा गर्नुहोस्](#clean-up))। उत्पादनको निरन्तर मूल्याङ्कन [पाठ १२](../lesson-12-production-monitoring/README.md).

## रोलब्याक

`rollback.md` कार्यविधि हो। छोटोमा: rollback भनेको routing परिवर्तन हो, redeploy होइन। Endpoint लाई `azd ai agent endpoint update`प्रयोग गरेर पछिल्लो राम्रो संस्करणमा pin गर्नुहोस्, त्यसपछि कुन संस्करणले जवाफ दिन्छ भनेर प्रमाणित गर्नुहोस्। हतारमा खराब संस्करण नमेटाउनुहोस्। Learn ले स्पष्ट रूपमा भन्छ—मेटाउनु rollback होइन।

## Pipeline लाई अझ सुरक्षित बनाउनुहोस्

| अभ्यास | किन |
| --- | --- |
| हरेक action लाई पूरा commit SHA मा pin गर्नुहोस्, र अन्त्यमा टिप्पणीमा संस्करण लेख्नुहोस् | Tag हरू परिवर्तन हुन सक्छन्। कसैले tag मा सम्झौता गर्‍यो भने, त्यो तपाईंको अधिकारसहित pipeline मा चल्छ। |
| Dependabot लाई pin हरू अद्यावधिक गर्न दिनुहोस् | तलको snippet हेर्नुहोस्। यसले SHA र टिप्पणी दुवैलाई एकसाथ अद्यावधिक गर्छ। |
| Action का लागि पूरा लम्बाइका commit SHA अनिवार्य गर्ने repository नीति चालू गर्नुहोस् | त्यसपछि समीक्षा प्रक्रियामा भर पर्नुको सट्टा, platform ले pin नगरिएको action अस्वीकार गर्छ। |
| `permissions: {}` सबैभन्दा माथि, अनि प्रत्येक job मा | Job ले आफूले नमागेको कुनै कुरा पाउँदैन। `id-token: write` Azure मा साइन इन गर्ने job हरूमा मात्र देखिन्छ। |
| `persist-credentials: false` checkout गर्दा | Job को token checkout गरिएको repository मा बाँकी रहँदैन। |
| कहिल्यै प्रयोग नगर्नुहोस् `pull_request_target` pull request को code सँग | यो secrets सहित चल्छ। यी टेम्प्लेटहरूले प्रयोग गर्छन् `pull_request`. |
| कहिल्यै नराख्नुहोस् `${{ github.event.* }}` text लाई `run:` | अविश्वसनीय शीर्षक र शाखाका नाम shell code बन्न सक्छन्। तिनलाई यसमार्फत पठाउनुहोस् `env:`. |
| नछाप्नुहोस् `azd env get-values` वा कच्चा `azd ai agent show` आउटपुट | तिनमा ID र endpoint हुन्छन्। आफूलाई चाहिने दुईवटा field मात्र छाप्नुहोस्। |
| Step `env:` ब्लकमा ID नराख्नुहोस्, किनकि ती लुकाउन सकिँदैन | GitHub ले step का `env:` मानहरू यसको लगको माथि छाप्छ, त्यसैले टेम्प्लेटहरूले रन ID लाई `$RUNNER_TEMP`. |
| मा भएका परिवर्तनहरू `.github/workflows/` Code Owners मार्फत समीक्षा गराउनुहोस् | एउटै repository को pull request ले Azure पहुँच पाउने workflow सम्पादन गर्न सक्छ। `evaluation` environment को स्वीकृति दोस्रो नियन्त्रण हो। |

Dependabot ले `.github/workflows/`भित्रका workflow मात्र पढ्छ, त्यसैले पहिले टेम्प्लेटहरू प्रतिलिपि गर्नुहोस्। यसलाई यस रूपमा सुरक्षित गर्नुहोस् `.github/dependabot.yml`:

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
| `azure/login` यससहित असफल हुन्छ `AADSTS70021`, मिल्ने federated identity रेकर्ड छैन | Job को OIDC subject सँग federated credential छैन। `environment:` प्रयोग गर्ने job हरूले environment subject प्रयोग गर्छन्, र `azd pipeline config` ले त्यस्ता credential बनाउँदैन। | यसका लागि credential थप्नुहोस् `repo:<owner>/<repo>:environment:<name>` ([चरण ३](#add-the-environment-credentials)). |
| `azure/login` ले ID token प्राप्त गर्न सक्दैन | Job मा `id-token: write`. | अनुमति छैन |
| `azd deploy` वा `azd ai agent delete` authorization त्रुटिसहित असफल हुन्छ (सामान्यतः HTTP 403) | पहिचानसँग परियोजनामा Foundry User वा Contributor भूमिका छैन। | परियोजनाको scope मा दुवै भूमिका प्रदान गर्नुहोस्। |
| `azd ai agent show` नयाँ azd environment मा असफल हुन्छ | `show` ले त्यस्ता मानहरू पढ्छ जुन `azd deploy` ले azd environment मा लेख्छ; नयाँ runner मा ती मानहरू पहिलेबाट हुँदैनन्। | चलाउनुहोस् `show` पछि `azd deploy` लाई, त्यही job मा। `azd ai agent endpoint show` नयाँ environment मा काम गर्छ। |
| `azd ai agent doctor` (बिना `--local-only`) मा असफल हुन्छ **Hosted agent हरू सक्रिय छन्** | त्यो परियोजनामा agent अझै deploy गरिएको छैन। | चलाउनुहोस् `azd deploy`। Pipeline ले deploy गर्नुअघि `--local-only` मात्र प्रयोग गर्छ। |
| “नयाँ commit आएको भए रोक्नुहोस्” | तपाईंले पुरानो run स्वीकृत गर्नुभयो वा फेरि चलाउनुभयो। | सबैभन्दा नयाँ run स्वीकृत गर्नुहोस्। Rollback भनेको फेरि pin गर्नु हो, फेरि run गर्नु होइन ([rollback.md](rollback.md)). |
| Smoke case यसमा असफल हुन्छ `contains_any` | वास्तविक regression भएको हुन सक्छ वा शब्दावली बदलिएको हुन सक्छ। | Job log मा जवाफ पढ्नुहोस्, आफ्नो laptop बाट उही case चलाउनुहोस् ([चरण २](#step-2-replay-the-smoke-cases))मा, त्यसपछि निर्देशनहरू सच्याउनुहोस् वा मिल्ने शब्दहरू बढाउनुहोस्। |
| मूल्याङ्कनमा `errored` पङ्क्ति छन् | पूर्वनिर्धारित response mapping ले tool-call पङ्क्तिमा त्रुटि दिन्छ। | नक्साङ्कन गर्नुहोस् `response` लाई `{{sample.output_text}}`. |
| `azd ai eval run start --eval <id>` असफल हुन्छ | पहिलो run मा मूल्याङ्कनको नाम र `--path`. | चाहिन्छ। Workflow ले गरेजस्तै नाम दिनुहोस्। |
| Gate चरण 2 सहित बाहिरिन्छ | गुणस्तरमा कमी आएको छ (हेर्नुहोस् [Exit codes](#exit-codes)). | Job summary तालिका पढ्नुहोस्, त्यसपछि agent वा थ्रेसहोल्ड सच्याउनुहोस्। |
| `azd ai eval` extension को अवस्था पढ्न नसकिएको चेतावनी दिन्छ | `delete` azd project बाहिर चलाइयो। यो चेतावनीले कुनै असर गर्दैन। | यसलाई बेवास्ता गर्नुहोस्। Evaluation मेटिएको छ भनी जाँच गर्नुहोस्। |
| Evaluation मा HTTP 429 आउँछ | Judge deployment को कोटा सकिएको छ। | पर्खनुहोस् र फेरि चलाउनुहोस्, कोटा बढाउनुहोस् वा CI का लागि छुट्टै deployment प्रयोग गर्नुहोस्। |
| “No tests/test_*.py” त्रुटि | Agent मा unit test छैन। | Test थप्नुहोस्। Test नभएको pipeline ले कुनै कुरा जाँच गर्दैन। |
| बाँकी रहेका agent का नाम `<agent>-pr<number>-<run id>` | Cleanup चरण चलेन। | ती Foundry portal मा मेटाउनुहोस्। |

## सफा गर्नुहोस्

अभ्यासका लागि वास्तविक pipeline बनाउनुभएको छ भने, आफूले सिर्जना गरेका कुरा हटाउनुहोस्:

```bash
azd ai agent delete dev-onboarding --force --no-prompt
azd ai eval delete dev-onboarding-pr-gate --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
az ad app delete --id <client-id>
```

पहिलो command ले त्यो agent मेटाउँछ जसलाई `dev-onboarding` service ले `azure.yaml` वर्णन गर्छ, र यसका सबै संस्करणहरू पनि। यसलाई agent को folder भित्र चलाउनुहोस्: azd ले service को नाम `azure.yaml`बाट खोज्छ, त्यसैले service को नामभन्दा फरक agent को नाम अस्वीकार गरिन्छ। एउटा संस्करण मेटाउन `--version <number>` थप्नुहोस्। `azd ai eval delete` ले evaluation र त्यसका run मेटाउँछ, तर त्यसले पढेको dataset मेटाउँदैन। `eval-data-<timestamp>` नाम भएका र पङ्क्तिहरू तपाईंको `evals/dataset.jsonl` सँग मेल खाने dataset परियोजनामै रहन्छन्, त्यसैले तिनलाई पनि सूचीबद्ध गरेर मेटाउनुहोस्। Dataset सम्बन्धी command हरू छुट्टै Beta `azure.ai.dataset` extension बाट आउँछन्, र [पाठ ९](../lesson-9-agent-optimizer/README.md#clean-up) ले यसलाई कसरी स्थापना गर्ने, command हरू र prefix का आधारमा dataset मेटाउनुअघि त्यसका पङ्क्ति जाँच्नु किन महत्त्वपूर्ण छ भन्ने देखाउँछ। त्यसपछि **सेटिङहरू** > **Environment हरू** भित्रका environment मेटाउनुहोस्, `AGENT_EVAL_ENABLED` variable हटाउनुहोस् र प्रतिलिपि गरिएका workflow पनि हटाउनुहोस्। App registration मेटाउँदा यसका federated credential हरू हट्छन्।

## के प्रमाणीकरण गरिएको छ

10 December 2026 मा azd 1.40.2, `azure.ai.agents` 1.3.1 र `azure.ai.evaluations` 1.0.0-beta.2 (**Beta**).

**live चलाउनुहोस्** फ्याँक्न मिल्ने Microsoft Foundry परियोजनामा, workflow ले चलाउने command हरू विकासकर्ता पहिचान प्रयोग गरेर हातैले चलाउँदै:

- पाठ ४ को `azure.yaml` लाई परीक्षणका लागि बनाइएको folder मा अपनाउनुहोस् `azd ai agent init --template`, त्यसपछि `azd deploy --no-prompt`.
- पाँचवटा smoke case (मध्ये 5 वटा सफल भए), चरण २ को runner script मार्फत [चरण २](#step-2-replay-the-smoke-cases) र सामान्य request का रूपमा [`rollback.md`](rollback.md)मा, bash र PowerShell दुवैमा।
- Endpoint लाई एउटा संस्करणमा pin गर्ने, नयाँ संस्करण deploy गर्ने, त्यसलाई promote गर्ने, `agent_reference.version`मार्फत उपलब्ध संस्करण जाँच्ने, rollback गर्ने र `azd ai agent delete --version`.
- मूल्याङ्कन `.agentignore` परिवर्तन: पाठ ४ को आफ्नै `.agentignore`, `azd package` ले `azure.yaml` लाई code package मा राख्छ। `azure.yaml` हटाएर, version selector परिवर्तन गरी `azd deploy --no-prompt` फेरि चलाउँदा कुनै नयाँ संस्करण बनेन।
- मूल्याङ्कन gate: `create`, `run start`, `run show --wait --fail-on`, `run output export`र `delete`सहित, जसमा प्रमाण फिल्टर, प्रति-evaluator थ्रेसहोल्ड र exit code समावेश छन्।
- हरेक pull request का लागि अस्थायी agent बनाउने प्रवाह र cleanup।
- `azd ai agent doctor --local-only` (७ सफल, ० असफल, ८ छोडिएका).

**अफलाइन जाँच गरिएको:** `tests/test_agent_cicd.py` दुवै कार्यप्रवाह पार्स गर्छ र यस README मा रहेका पिनहरू, अनुमतिहरू, ट्रिगरहरू, स्मोक परीक्षणका केसहरू, मूल्याङ्कन फाइलहरू, प्रमाण फिल्टर, तथा आदेश र फ्ल्यागहरू जाँच गर्छ। `actionlint` ShellCheck 1.7.12 ले दुवै टेम्प्लेटमा कुनै समस्या देखाएन।

**चलाइएको छैन:**

- GitHub-hosted workflow run, त्यसैले वातावरणीय स्वीकृतिहरू, runner बाट OIDC साइन-इन, काम स्वीकृतिको प्रतीक्षामा हुँदा समवर्ती व्यवहार, र आर्टिफ्याक्ट अपलोड परीक्षण गरिएका छैनन्।
- `azd pipeline config` र `az ad app federated-credential create`। तिनका विवरणहरू help text र azd को स्रोतबाट लिइएका हुन्।
- उक्त `microsoft/ai-agent-evals` एक्सन।
- Azure भूमिकाहरूको न्यूनतम सेट। पुनःचलनमा विकासकर्ता पहिचान प्रयोग गरिएको थियो।
- एजेन्ट मेटाउँदा त्यसको Entra agent पहिचान पनि मेटिन्छ कि मेटिँदैन।
- छुट्टाछुट्टै staging र production परियोजनाहरू। पुनःचलनमा दुवै चरणका लागि एउटै परियोजना प्रयोग गरिएको थियो।

## स्रोतहरू

- [CI सेटअप गर्नुहोस्/Azure Developer CLI मार्फत hosted agents का लागि CD](https://learn.microsoft.com/azure/foundry/agents/how-to/set-up-ci-cd-cli) (पूर्वावलोकन)
- [CI सेटअप गर्नुहोस्/hosted agent का लागि CD](https://learn.microsoft.com/azure/foundry/agents/quickstarts/set-up-cicd-hosted-agent)
- [GitHub Action मा मूल्याङ्कन कसरी चलाउने](https://learn.microsoft.com/azure/foundry/how-to/evaluation-github-action) (पूर्वावलोकन)
- [azd CLI मार्फत एजेन्ट मूल्याङ्कन चलाउनुहोस्](https://learn.microsoft.com/azure/foundry/observability/how-to/azure-developer-cli-evaluation) (पूर्वावलोकन)
- [Microsoft Foundry evaluations extension को परिचय](https://learn.microsoft.com/azure/developer/azure-developer-cli/extensions/foundry-evaluations-extension)
- [Azure Developer CLI मार्फत hosted agents लाई production मा प्रवर्द्धन गर्नुहोस्](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-production)
- [hosted agents व्यवस्थापन गर्नुहोस्](https://learn.microsoft.com/azure/foundry/agents/how-to/manage-hosted-agent)
- [Microsoft Foundry मा एजेन्ट विकास जीवनचक्र](https://learn.microsoft.com/azure/foundry/agents/concepts/development-lifecycle)
- [Foundry Agent Service मा hosted agents](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [मोडेल अवकाश तालिका](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [OpenID Connect मार्फत GitHub Actions बाट Azure मा प्रमाणीकरण गर्नुहोस्](https://learn.microsoft.com/azure/developer/github/connect-from-azure-openid-connect)
- [CI का लागि Azure Developer CLI को समर्थनबारे जान्नुहोस्/CD पाइपलाइनहरू](https://learn.microsoft.com/azure/developer/azure-developer-cli/configure-devops-pipeline)
- [azd 1.40.2 को संस्करण टिप्पणीहरू](https://github.com/Azure/azure-dev/releases/tag/azure-dev-cli_1.40.2)
- [OpenID Connect मार्फत सुरक्षा कडाइबारे](https://docs.github.com/en/actions/security-for-github-actions/security-hardening-your-deployments/about-security-hardening-with-openid-connect)
- [डिप्लोयमेन्टका लागि वातावरणहरू व्यवस्थापन गर्ने](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments)
- [सुरक्षित प्रयोग सन्दर्भ](https://docs.github.com/en/actions/reference/security/secure-use)
- [Dependabot मार्फत आफ्ना actions अद्यावधिक राख्ने](https://docs.github.com/en/code-security/dependabot/working-with-dependabot/keeping-your-actions-up-to-date-with-dependabot)
- [कामको कार्यान्वयन नियन्त्रण गर्न सर्तहरू प्रयोग गर्ने](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-jobs-with-conditions)
- [`JFolberth/ai-smoketest`](https://github.com/JFolberth/ai-smoketest) र [`microsoft/ai-agent-evals`](https://github.com/microsoft/ai-agent-evals)

## अर्का चरणहरू

- रिलिजपछि एजेन्टलाई निगरानी गर्नुहोस्: [पाठ १२: उत्पादन निगरानी](../lesson-12-production-monitoring/README.md).
- अर्को रिलिजअघि एजेन्टका traces बाट सुधार गर्नुहोस्: [पाठ ९: Agent Optimizer](../lesson-9-agent-optimizer/README.md).
- आफ्नो एजेन्टमा निर्धारित काम चलाउनुहोस्: [पाठ १०: routines](../lesson-10-routines/README.md).
- एजेन्टलाई memory र skills दिनुहोस्: [पाठ १४: memory र skills](../lesson-14-memory-and-skills/README.md).
- डिप्लोयमेन्टलाई नै फेरि हेर्नुहोस्: [पाठ ४](../lesson-4-agentdeployment/README.md) र [पाठ ५](../lesson-5-hosted-agents-production/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**अस्वीकरण**:
यो दस्तावेज़ AI अनुवाद सेवा [Co-op Translator](https://github.com/Azure/co-op-translator) प्रयोग गरेर अनुवाद गरिएको हो। हामी सही हुन प्रयास गर्छौं, तर कृपया जानकार हुनुस् कि स्वचालित अनुवादमा त्रुटिहरू वा अशुद्धताहरू हुन सक्छन्। मूल दस्तावेज़ यसको मूल भाषामा आधिकारिक स्रोत मानिनुपर्छ। महत्वपूर्ण जानकारीका लागि व्यावसायिक मानव अनुवाद सिफारिस गरिन्छ। यस अनुवादको प्रयोगबाट उत्पन्न कुनै पनि गलत बुझाइ वा त्रुटिको लागि हामी जिम्मेवार छैनौं।
<!-- CO-OP TRANSLATOR DISCLAIMER END -->