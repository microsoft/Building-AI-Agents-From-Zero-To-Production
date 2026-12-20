# पाठ १३: CI/CD प्रयोग गरेर एजेन्टहरू डिप्लोय गर्नुहोस्/CD

पाठ ४ र ५ मा तपाईंले Developer Onboarding एजेन्टलाई हातैले डिप्लोय गर्नुभयो `azd deploy`। पहिलो रिलिजका लागि त्यो ठीक हुन्छ। दसौँ रिलिजका लागि भने हुँदैन: कुन संस्करण चलिरहेको छ कसैलाई याद हुँदैन, कसैले जाँचहरू फेरि चलाउँदैन, र खराब prompt परिवर्तन कसैले पढ्नुअघि नै प्रयोगकर्तासम्म पुग्छ।

यस पाठमा तपाईं त्यही एजेन्टका लागि pipeline तयार गर्नुहुन्छ। हरेक pull request को मूल्याङ्कन गरिन्छ। हरेक merge बिल्ड, परीक्षण र staging मा डिप्लोय हुन्छ, smoke परीक्षण गरिन्छ, अनि कुनै व्यक्तिले स्वीकृति दिएपछि मात्र production मा पठाइन्छ। तपाईंले प्रतिलिपि गरेर तयार पार्न मिल्ने दुईवटा GitHub Actions workflow, आफ्नो ल्यापटपमा फेरि चलाउन मिल्ने smoke-test फाइल, एउटा सानो मूल्याङ्कन, र rollback का लागि कार्यविधि पाउनुहुन्छ।

> **स्थिति:** १० डिसेम्बर २०२६ मा जाँच गरिएको। `azd ai eval` आदेश (एक्सटेन्सनको `azure.ai.evaluations` संस्करण 1.0.0-beta.2) र `microsoft/ai-agent-evals` GitHub Action **बीटा**, र होस्ट गरिएका एजेन्टहरूका लागि Learn CI/CD निर्देशनका केही भागलाई **(पूर्वावलोकन)**. भनी चिनाइएको छ। आदेश र तिनको नतिजा परिवर्तन हुन सक्छ। Learn पृष्ठहरू [स्रोतहरू](#sources).

> **के प्रमाणित गरिएको छ:** भित्रका अफलाइन परीक्षणहरूले `tests/test_agent_cicd.py` र `actionlint` दुवै workflow टेम्प्लेट जाँच्छन्। workflow ले चलाउने आदेशहरू azd 1.40.2 र `azure.ai.agents` 1.3.1. **प्रयोग गरेर अस्थायी Microsoft Foundry परियोजनामा हातैले पुनः चलाइएका थिए। GitHub-hosted workflow चलाइएको छैन, र `azd pipeline config` चलाइएको छैन.** पूरा सूची यहाँ छ: [के प्रमाणित गरिएको छ](#what-is-validated).

## सिकाइका उद्देश्यहरू

यो पाठ पूरा गरेपछि तपाईं:

- एजेन्ट डेलिभर गर्नु र साधारण एप डेलिभर गर्नुबीचको भिन्नता व्याख्या गर्न सक्नुहुन्छ।
- पासवर्डबिनाको GitHub-to-Azure साइन-इन (OIDC)सेटअप गर्न र यसले ठ्याक्कै के `azd pipeline config` बनाउँछ भन्ने बुझ्न सक्नुहुन्छ।
- मूल्याङ्कनको उत्तीर्ण दरका आधारमा pull request रोक्न सक्नुहुन्छ `azd ai eval`.
- परीक्षण नभएको संस्करणमा ट्राफिक नपठाई, staging मा डिप्लोय गर्न, smoke परीक्षण गर्न र स्वीकृति लिएर production मा पठाउन सक्नुहुन्छ।
- endpoint लाई पहिलेदेखि राम्रो रहेको संस्करणतर्फ देखाएर rollback गर्न सक्नुहुन्छ।
- pipeline लाई सस्तो, fork pull request का लागि सुरक्षित र supply-chain आक्रमणविरुद्ध बलियो बनाउन सक्नुहुन्छ।

## पूर्वापेक्षाहरू

| तपाईंलाई यी कुराहरू चाहिन्छ | किन |
| --- | --- |
| कम्तीमा एकपटक डिप्लोय गरिएको पाठ ४ को होस्ट गरिएको एजेन्ट | pipeline ले `lesson-4-agentdeployment/hosted-agent`. |
| [पाठ ३ का](../lesson-3-agent-evals/README.md) (मूल्याङ्कनहरू) | गेटले evaluator ले अङ्क दिने तरिका पुनः प्रयोग गर्छ। |
| तपाईंले व्यवस्थापन गर्न सक्ने GitHub repository, र त्यसमा environments | Environments मा स्वीकृतिहरू र प्रत्येक चरणका variables राखिन्छन्। GitHub Free योजनामा environments सार्वजनिक repository का लागि मात्र उपलब्ध छन्। |
| Azure Developer CLI (`azd`) संस्करण 1.40.2 वा पछिल्लो | टेम्प्लेटहरूले 1.40.2 निश्चित गर्छन्। |
| यो `azure.ai.agents` एक्सटेन्सन (1.3.1) | यसरी स्थापना गर्नुहोस्: `azd extension install azure.ai.agents --version 1.3.1`. |
| यो `azure.ai.evaluations` एक्सटेन्सन (**बीटा**, संस्करण 1.0.0-beta.2) | यसरी स्थापना गर्नुहोस्: `azd extension install azure.ai.evaluations --version 1.0.0-beta.2`। यो `microsoft.foundry` एक्सटेन्सन प्याकेजमा समावेश छैन, त्यसैले यसलाई छुट्टै स्थापना गर्नुहोस्। |
| Python 3.13 | पाठ ४ को एजेन्टका परीक्षणहरू CI मा 3.13 मा चल्छन्। |
| GitHub CLI (`gh`) | variables सेट गर्छ र action pin हरू प्रमाणित गर्छ। |
| `jq` र `yq` (वैकल्पिक) | आफ्नो मेसिनमा workflow का चरणहरू पुनः चलाउनुहोस्। टेम्प्लेटहरूले GitHub-hosted runner मा पहिलेदेखि उपलब्ध प्रतिलिपिहरू प्रयोग गर्छन्। |
| Microsoft Entra app registration सिर्जना गर्ने र Foundry परियोजनामा भूमिका तोक्ने अनुमति | OIDC का लागि pipeline को पहिचान चाहिन्छ। तपाईंले अनुमति पाउन नसकेमा प्रशासकलाई सोध्नुहोस्। |

टेम्प्लेटहरूले model deployment को नाम `MODEL_DEPLOYMENT` variable बाट पढ्छन्, र यो पाठमा chat का लागि `gpt-5.1` तथा मूल्याङ्कनको judge का लागि प्रयोग गरिएको छ। मोडेलहरू प्रकाशित समयतालिकाअनुसार सेवा बन्द गरिन्छन्, त्यसैले pipeline का लागि deployment छान्नुअघि [मोडेल सेवा-समाप्ति समयतालिका](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) जाँच्नुहोस्—विशेष गरी महिनौँसम्म चल्ने pipeline का लागि।

## एजेन्ट डेलिभरी र एप डेलिभरीबीचको भिन्नता

एजेन्ट pipeline मा पनि अरू pipeline सरहका चरण हुन्छन्: build, test, deploy, release। फरक यति हो कि प्रत्येक चरणले के कुराको प्रत्याभूति दिन सक्छ।

| चासोको विषय | साधारण एपको pipeline | एजेन्टको pipeline |
| --- | --- | --- |
| परीक्षण उत्तीर्ण हुनुको अर्थ | उही इनपुट, उही आउटपुट। तपाईं बराबरी जाँच्नुहुन्छ। | एउटै prompt ले हरेक पटक फरक शब्दावलीमा उत्तर दिन्छ। **Smoke case हरू** एजेन्ट चलिरहेको छ र आफ्नो दायराभित्र छ भनी प्रमाणित गर्न, केस-असंवेदनशील र केही खुकुला substring जाँच्छन्। **मूल्याङ्कनले** गुणस्तर मापन गर्छ: judge मोडेलले डेटासेटका उत्तरहरूलाई अङ्क दिन्छ, र गेटको मापदण्ड उत्तीर्ण दर हुन्छ, “सबै हरियो” होइन। |
| commit नगरी के परिवर्तन हुन्छ | लगभग केही पनि हुँदैन: dependencies लक गरिएका हुन्छन्। | मोडेल deployment का (संस्करणको सेवा बन्द हुन्छ, quota फेरिन्छ), tool endpoint र vector store को सामग्री पनि बदलिन्छ। त्यसैले उही commit ले अर्को हप्ता फरक व्यवहार गर्न सक्छ; समयतालिकाअनुसार पनि जाँच चलाउनुहोस् ([पाठ १२](../lesson-12-production-monitoring/README.md)). |
| डिप्लोय गर्नु र रिलिज गर्नु | डिप्लोय नै रिलिज हो। | `azd deploy` यसले नयाँ, अपरिवर्तनीय एजेन्ट **संस्करण**. सिर्जना गर्छ। कुनै संस्करण pin नगरेसम्म एजेन्टको endpoint ले पछिल्लो संस्करण दिन्छ। रिलिज भनेको routing परिवर्तन हो, त्यसैले पहिले production संस्करण pin गर्नुहोस्। |
| Rollback | पुरानो build फेरि डिप्लोय गर्नुहोस्। | endpoint लाई पुरानो संस्करणतर्फ देखाउनुहोस्। संस्करणहरू नमेटेसम्म रहन्छन्, र संस्करण नम्बर फेरि प्रयोग गरिँदैन। |
| पहिचानहरू | एउटै deployment पहिचान। | pipeline को पहिचानले डिप्लोय गर्छ। प्रत्येक एजेन्टको आफ्नै पहिचानले चल्ने समयमा मोडेल र tool प्रयोग गर्छ। प्रत्येकलाई आवश्यक पर्ने भूमिका मात्र दिनुहोस्। |
| Environments | प्रायः एउटै एपमा धेरै slot हुन्छन्। | Learn ले प्रत्येक environment का लागि छुट्टै Foundry परियोजना सिफारिस गर्छ। |
| परीक्षण चलाउने लागत | CPU मिनेट। | मोडेलका token पनि। पाँच पङ्क्तिको मूल्याङ्कनमा करिब १० देखि १२ हजार judge token लागेको थियो र यस पाठको पुनःचलгалमा करिब एक मिनेट लागेको थियो। |

## यस पाठमा के छ

| पथ | यसमा के छ |
| --- | --- |
| `workflows/deploy-hosted-agent.yml` | Push गर्दा `main`: build र test, staging मा deploy, smoke test, अनि स्वीकृतिपछि production मा promote गर्नुहोस्। |
| `workflows/evaluate-agent.yml` | Pull request गेट: सबैका लागि अफलाइन जाँच, र उही repository का pull request का लागि प्रत्यक्ष मूल्याङ्कन। |
| `smoke-cases.json` | पाठको smoke workflow ले प्रयोग गर्ने ढाँचाका पाँचवटा पुनः चलाउन मिल्ने smoke case। |
| `evals/azure.eval.yaml`, `evals/dataset.jsonl` | मूल्याङ्कनको परिभाषा र यसको पाँच-पङ्क्तिको dataset। |
| `evals/evidence.jq` | अनुमतिसूचीबाट प्रमाणको artifact बनाउँछ, त्यसैले एजेन्टका उत्तरहरू run बाहिर जाँदैनन्। |
| `rollback.md` | Rollback कार्यविधि। |

Workflow हरू यो फोल्डरमा छन्, `.github/workflows/`मा होइन; त्यसैले ती पाठको repository मा कहिल्यै चल्दैनन्। प्रयोग गर्न तिनलाई आफ्नै repository मा प्रतिलिपि गर्नुहोस् ([चरण ५](#step-5-copy-and-adapt-the-templates)).

## pipeline एक नजरमा

```text
pull request ──> offline-checks ──> live-eval ───────────────────────────> merge
                  tests, JSON,       temporary agent + evaluation,
                  dataset size       gate at a pass rate of 0.8, cleanup

push to main ──> build-test ──> deploy-staging ──> promote-production
                  no Azure       smoke test         approval, pin, deploy candidate,
                                                    smoke test, promote, verify
```

| गेट | कहाँ | pipeline कहिले रोकिन्छ |
| --- | --- | --- |
| Unit test | `build-test`, `offline-checks` | कुनै एजेन्ट परीक्षण असफल भएमा वा एजेन्टमा परीक्षण नै नभएमा। |
| `azd ai agent doctor --local-only` | `build-test` | परियोजनाको परिभाषा वा packaging फाइल बिग्रिएको अवस्थामा। Azure मा साइन-इन हुँदैन। |
| Smoke case | `deploy-staging`, `promote-production` | डिप्लोय गरिएको संस्करणले उत्तर नदिएमा वा आफ्नो भूमिकाको दायराबाहिर गएमा। |
| मूल्याङ्कन उत्तीर्ण दर | `live-eval` | ८० प्रतिशतभन्दा कम पङ्क्ति उत्तीर्ण भएमा। |
| Environment स्वीकृति | `evaluation`, `production` | आवश्यक समीक्षकले स्वीकृति नदिएको अवस्थामा। |
| सेवा दिइएको संस्करणको जाँच | `promote-production` | endpoint ले भर्खर promote गरिएको संस्करण नदिएमा। |

## चरण १: आफ्नै मेसिनमा जाँच चलाउनुहोस्

चलाउनुहोस्— `build-test` job ले जे चलाउँछ त्यही, ताकि pipeline असफल हुँदा तपाईं अचम्ममा नपर्नुहोस्।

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

त्यसपछि अफलाइन परियोजना जाँच चलाउनुहोस्। यसका लागि साइन-इन आवश्यक छैन: placeholder मानहरूले Foundry परियोजनाको ठाउँ लिन्छन्।

```bash
azd env new offline --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT https://offline.invalid/api/projects/sample
azd env set MODEL_DEPLOYMENT offline-model
azd env set VECTOR_STORE_ID vs_offline
azd ai agent doctor --local-only --no-prompt
```

कम्तीमा एउटा जाँच उत्तीर्ण भए र कुनै जाँच असफल नभए आदेशले 0 फर्काउँछ; कुनै जाँच असफल भए 1, र सबै जाँच छोडिए 2 फर्काउँछ। `azd env new` ले नयाँ environment लाई पूर्वनिर्धारित बनाउँछ; त्यसैले काम सकिएपछि `.azure/offline` फोल्डर मेटाएर `azd env select <your-environment>` चलाउनुहोस्, अनि आफ्नै environment मा फर्कनुहोस्।

## चरण २: smoke case हरू पुनः चलाउनुहोस्

`smoke-cases.json` पाठको smoke workflow ले प्रयोग गर्ने फाइलकै ढाँचामा छ। प्रत्येक केसले एजेन्टको Responses endpoint मा prompt पठाउँछ र जवाफ जाँच्छ:

| दाबी | अर्थ |
| --- | --- |
| `status` | HTTP स्थिति ठ्याक्कै मिल्नुपर्छ। |
| `contains_any` | शब्दहरूमध्ये कम्तीमा एउटा देखिनुपर्छ। |
| `contains_all` | हरेक शब्द देखिनुपर्छ। |
| `contains_none` | कुनै पनि शब्द देखिनु हुँदैन। |

मिलान गर्दा अक्षरको ठूलो-सानो रूप बेवास्ता गरिन्छ, त्यसैले एजेन्टले उत्तरका शब्द फेरबदल गरे पनि यसले काम गर्छ। `save_response_id_as` र `use_previous_response_id` दुई turn लाई जोड्छन्; एजेन्टले तपाईंले भनेको कुरा सम्झन्छ कि सम्झँदैन भनेर `threading-turn-2` जाँच्ने तरिका यही हो।

Smoke case थोरै र कम खर्चिला राख्नुहोस्। तिनले एजेन्ट चलिरहेको छ र आफ्नो दायराभित्र छ भन्ने प्रमाणित गर्छन्। मूल्याङ्कनले गुणस्तर जाँच्छ।

pipeline ले यी case हरू `JFolberth/ai-smoketest` action मार्फत चलाउँछ। उही commit मा pin गरिएको runner script तपाईं आफ्नो ल्यापटपबाट पनि चलाउन सक्नुहुन्छ। पहिले एजेन्ट डिप्लोय गरेर यसले बनाएको संस्करण पढ्नुहोस्:

```bash
cd lesson-4-agentdeployment/hosted-agent
azd deploy --no-prompt
azd ai agent show dev-onboarding -o json
```

यो `show` आउटपुटमा ID हरू समावेश हुन्छन्, त्यसैले आवश्यक field मात्र पढ्नुहोस्: `name`, `version` र `status`.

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

लाई `--agent-version 1` ले जनाएको संस्करणले बदल्नुहोस्। endpoint ले दिने संस्करण जाँच्न flag नराख्नुहोस्। `show` लाई `FOUNDRY_PROJECT_ENDPOINT` मा सेट गर्नुहोस् `https://<your-account>.services.ai.azure.com/api/projects/<your-project>`। काम सकिएपछि `smoke-tests.py` मेटाउनुहोस्। यो डाउनलोड गरिएको प्रतिलिपि हो, पाठको अंश होइन।

## चरण ३: GitHub लाई गोप्य कुञ्जीबिना Azure मा साइन-इन गर्न दिनुहोस्

OpenID Connect (OIDC) ले workflow लाई अल्पकालीन GitHub token साटेर Azure token लिन दिन्छ। तपाईंले कुनै पासवर्ड भण्डारण गर्नु पर्दैन। Azure ले एउटा **संघीय प्रमाणपत्र** मा भरोसा गर्छ, जसले भन्छ: यो repository र यो subject बाट आएका token ले यो app का रूपमा काम गर्न सक्छन्। `azure/login` action ले token साट्ने काम गर्छ। `azd config set auth.useAzCliAuth true` त्यसपछि azd लाई त्यही Azure CLI session पुनः प्रयोग गर्न लगाउँछ।

पहिचान सिर्जना गर्ने दुई तरिका छन्:

| | `azd pipeline config` | हाते (portal वा `az`) |
| --- | --- | --- |
| मेहनत | एउटै अन्तरक्रियात्मक आदेश। | थप चरणहरू। |
| भूमिकाहरू | पूर्वनिर्धारित रूपमा Contributor र User Access Administrator प्रदान गर्छ। `--principal-role` ले भूमिकाहरू परिवर्तन गर्छ। | Learn ले सूचीकृत गरेका भूमिका तपाईंले दिनुहुन्छ: **Foundry User** र **Contributor** Foundry परियोजनामा। |
| संघीय प्रमाणपत्रहरू | केवल branch र pull request का subject। | तपाईंले प्रयोग गर्ने प्रत्येक subject का लागि एउटा, environment सहित। |
| Variables | repository variables लेख्छ। | तपाईं आफैँ लेख्नुहुन्छ। |
| उपयुक्त | sandbox subscription मा सिक्नका लागि। | साझा र production subscription का लागि। |

### ले के `azd pipeline config` गर्छ

`azd pipeline config` त्यो अन्तरक्रियात्मक हो। azd ले CI मा आफैँ no-prompt mode चालु गरे पनि यसलाई `--no-prompt`सँग चलाउन सकिँदैन। यसले तपाईंको tenant परिवर्तन गर्ने भएकाले यो पाठमा **आदेश** चलाइएन। तलको विवरण command help र azd 1.40.2 को source बाट लिइएको हो।

```bash
azd pipeline config
```

यो आदेशले:

1. सिर्जना गर्छ वा पुनः प्रयोग गर्छ (`--principal-id`, `--principal-name`), Microsoft Entra app registration र service principal।
2. यसलाई भूमिका तोक्छ। पूर्वनिर्धारित रूपमा तपाईंको subscription मा Contributor र User Access Administrator दिन्छ, जुन deployment pipeline लाई चाहिनेभन्दा धेरै हो।
3. issuer `https://token.actions.githubusercontent.com` र audience `api://AzureADTokenExchange`प्रयोग गरी federated credential थप्छ। subject हरू `repo:<owner>/<repo>:pull_request`, तपाईंको हालको branch र `main`.
4. repository **variables**, secret होइनन्: `AZURE_ENV_NAME`, `AZURE_LOCATION`, `AZURE_SUBSCRIPTION_ID`, `AZURE_TENANT_ID` र `AZURE_CLIENT_ID`। यी ID हरू credential होइनन्। Secret भने `pipeline.secrets` बाट मात्र आउँछन् `azure.yaml`.
5. एउटा प्रारम्भिक `.github/workflows/azure-dev.yml` थप्छ `id-token: write`यदि तपाईंको repository मा कुनै workflow छैन भने। यो pin गरिएको छैन र यसको शीर्ष-स्तरमा

यसले **बनाउँदैन** GitHub वातावरणहरूका लागि फेडरेटेड क्रेडेन्सियलहरू। यदि तपाईंले पुरानो azd प्रयोग गर्नुभएको थियो र तपाईंका Bicep वा Terraform प्यारामिटरहरूमा उद्धरण चिन्ह, ब्याकस्ल्यास वा नयाँ लाइनहरू छन् भने, azd 1.40.2 मा अपग्रेड गरेपछि यसलाई फेरि चलाउनुहोस्, किनकि यस रिलिजले ती मानहरू भण्डारण गर्ने तरिका परिवर्तन गरेको थियो (रिलिज नोटहरू हेर्नुहोस् [स्रोतहरू](#sources)).

प्रयोग नगर्नुहोस् `--auth-type client-credentials` यो पाइपलाइनका लागि। यसले लामो समयसम्म कायम रहने गोप्य मान सिर्जना गर्छ, जुन OIDC ले रोक्ने कुरा नै हो।

### वातावरणका क्रेडेन्सियलहरू थप्नुहोस्

घोषणा गर्ने कामले `environment:` OIDC subject प्राप्त गर्छ `repo:<owner>/<repo>:environment:<name>`। टेम्प्लेटहरूमा भएका तीनवटै वातावरणका लागि आफ्नै फेडरेटेड क्रेडेन्सियल चाहिन्छ:

| काम | वातावरण | Subject |
| --- | --- | --- |
| `live-eval` | `evaluation` | `repo:<owner>/<repo>:environment:evaluation` |
| `deploy-staging` | `staging` | `repo:<owner>/<repo>:environment:staging` |
| `promote-production` | `production` | `repo:<owner>/<repo>:environment:production` |

यसलाई यस रूपमा सुरक्षित गर्नुहोस् `credential-production.json`, त्यसपछि आफ्नै नाम र subject राखेर अरू दुईका लागि पनि दोहोर्याउनुहोस्। पाठका लागि यो चरण चलाइएको थिएन:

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

त्यसपछि कोड डिप्लोयमेन्टका लागि Learn ले सूचीबद्ध गरेका भूमिकाहरू पहिचानलाई दिनुहोस्, **Foundry User** र **Contributor**, लक्षित Foundry प्रोजेक्टमा। भूमिका प्रोजेक्टमा मात्र तोक्नुहोस्, सदस्यतामा होइन। कन्टेनर डिप्लोयमेन्टका लागि Azure Container Registry का थप भूमिकाहरू चाहिन्छ। उत्पादनका लागि छुट्टै Foundry प्रोजेक्ट र सम्भव भए छुट्टै पहिचान प्रयोग गर्नुहोस्।

## चरण ४: वातावरण र चरहरू सिर्जना गर्नुहोस्

यहाँ वातावरणहरू सिर्जना गर्नुहोस् **सेटिङहरू** > **वातावरणहरू**:

| वातावरण | यसले प्रयोग गर्ने | सुरक्षा |
| --- | --- | --- |
| `evaluation` | पुल अनुरोधको प्रत्यक्ष मूल्याङ्कन | आवश्यक समीक्षकहरू। एउटै रिपोजिटरीको पुल अनुरोधले कार्यप्रवाह फाइल सम्पादन गर्न सक्छ, त्यसैले यो स्वीकृतिले समीक्षा नभएको कोडलाई Azure सम्म पुग्नबाट रोक्छ। |
| `staging` | स्टेजिङमा डिप्लोय गर्नुहोस् | डिप्लोयमेन्ट शाखाहरू: `main` मात्र। |
| `production` | उत्पादनमा प्रवर्द्धन गर्नुहोस् | आवश्यक समीक्षकहरू (छ जनासम्म), **आफैँले समीक्षा गर्न रोक्नुहोस्**, डिप्लोयमेन्ट शाखाहरू: `main` मात्र। |

कामको `environment:` ले कुन वातावरणका चर र गोप्य मान पढ्ने भन्ने निर्धारण गर्छ, र वातावरणका गोप्य मानहरू स्वीकृति पार भएपछि मात्र काममा उपलब्ध हुन्छन्। त्यसैले टेम्प्लेटहरूले हरेक वातावरणबाट Foundry का मानहरू पढ्छन्। यसको एक मात्र अपवाद `AGENT_EVAL_ENABLED`हो: `live-eval` कामको `if:` ले वातावरण थाहा हुनुअघि नै मूल्याङ्कन गरिन्छ, त्यसैले त्यो स्विच **रिपोजिटरी** चर हुनुपर्छ।

यी चरहरू थप्नुहोस् **हरेक** वातावरणमा, त्यस वातावरणका आफ्नै मानहरू राखेर। प्रयोग गर्नुहोस् `gh variable set` वा सेटिङ्स पृष्ठ:

| नाम | मान |
| --- | --- |
| `AZURE_CLIENT_ID` | एप दर्ताको अनुप्रयोग (क्लाइन्ट) ID। |
| `AZURE_TENANT_ID` | तपाईंको Entra टेनेन्ट ID। |
| `AZURE_SUBSCRIPTION_ID` | Foundry प्रोजेक्ट रहेको सदस्यता। |
| `AZURE_LOCATION` | प्रोजेक्टको क्षेत्र, उदाहरणका लागि `swedencentral`. |
| `FOUNDRY_PROJECT_ENDPOINT` | `https://<your-account>.services.ai.azure.com/api/projects/<your-project>` |
| `AZURE_AI_PROJECT_ID` | प्रोजेक्टको Azure स्रोत ID, `/subscriptions/<id>/resourceGroups/<group>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>`. |
| `MODEL_DEPLOYMENT` | त्यस प्रोजेक्टमा मोडेल डिप्लोयमेन्टको नाम, उदाहरणका लागि `gpt-5.1`. |
| `VECTOR_STORE_ID` | Lesson 4 एजेन्टले खोज्ने भेक्टर स्टोर। |

```bash
gh variable set FOUNDRY_PROJECT_ENDPOINT --env staging --body "https://<your-account>.services.ai.azure.com/api/projects/<your-project>"
gh variable set MODEL_DEPLOYMENT --env staging --body "gpt-5.1"
```

त्यसपछि प्रत्यक्ष मूल्याङ्कन खोल्नुहोस्। यो रिपोजिटरी चर सेट नगरेसम्म बन्द हुन्छ:

```bash
gh variable set AGENT_EVAL_ENABLED --body "true"
```

### गोप्य मान कि चर?

| मान | यस रूपमा भण्डारण गर्नुहोस् | किन |
| --- | --- | --- |
| क्लाइन्ट, टेनेन्ट र सदस्यता ID | चर (वा तपाईंको संस्थाले रुचाएमा वातावरणको गोप्य मान) | यीले पहिचान गर्छन्। यी क्रेडेन्सियल होइनन्: कसले साइन इन गर्न पाउँछ भन्ने कुरा फेडरेटेड क्रेडेन्सियलको subject ले निर्धारण गर्छ। टेम्प्लेटहरूले पढ्छन् `secrets.X || vars.X`, त्यसैले दुवैमध्ये जुनसुकै प्रयोग गर्न सकिन्छ। |
| Foundry endpoint, project ID, model name | चर | कन्फिगरेसन। |
| पासवर्ड, कुञ्जी, क्लाइन्ट गोप्य मान | कहीं पनि होइन। | OIDC ले तिनलाई हटाउँछ। थप्नै परे, वातावरणको गोप्य मानका रूपमा भण्डारण गर्नुहोस् र कहिल्यै प्रिन्ट नगर्नुहोस्। |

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

पुस गर्नुअघि यी परिवर्तन गर्नुहोस्:

| कहाँ | के |
| --- | --- |
| `env:` हरेक फाइलको माथि | `AGENT_DIR`, `SERVICE` (सेवाको नाम `azure.yaml`), `SMOKE_CASES`र पिन गरिएका संस्करणहरू। |
| `paths:` फिल्टरहरू | फिल्टरहरूले पढ्न सक्दैनन् `env`, त्यसैले शाब्दिक पथहरू पनि परिवर्तन गर्नुहोस्। |
| `PASS_RATE`, `MAX_ROWS` | गेटको सीमा र डेटासेटको आकार सीमा `evaluate-agent.yml`. |
| `evals/azure.eval.yaml` | `target.name` र आफ्नै डेटासेट। |

टेम्प्लेटहरूमा भएका हरेक कार्य पूर्ण commit SHA मा पिन गरिएका छन् र संस्करण पछिल्लो टिप्पणीमा दिइएको छ। हरेक पिन आफैँ जाँच्नुहोस्। यो आदेशले ट्यागले जनाउने commit प्रिन्ट गर्छ:

```bash
gh api repos/actions/checkout/commits/v7.0.1 --jq .sha
```

का लागि `actions/checkout` मा `v7.0.1` यसले प्रिन्ट गर्छ `3d3c42e5aac5ba805825da76410c181273ba90b1`, जुन टेम्प्लेटहरूमा भएको मान हो।

## डिप्लोय कार्यप्रवाह कसरी काम गर्छ

`deploy-hosted-agent.yml` पुस हुँदा चल्छ `main` जसले एजेन्ट, स्मोक केस वा कार्यप्रवाह परिवर्तन गर्छ, र माग गर्दा पनि। यसको माथिल्लो तहका `permissions` खाली छन्। हरेक कामले आवश्यक पर्ने कुरा मात्र माग्छ, र दुईवटा डिप्लोय कामले मात्र पाउँछन् `id-token: write`.

### निर्माण र परीक्षण

`build-test` सँग Azure पहुँच हुँदैन। यसले एजेन्टका निर्भरता स्थापना गर्छ, यसको एकाइ परीक्षण चलाउँछ (र कुनै परीक्षण नभए असफल हुन्छ, किनकि परीक्षण नभएको पाइपलाइनले केही पनि जाँच्दैन), प्रमाणीकरण गर्छ `smoke-cases.json` सँग `jq`, त्यसपछि चलाउँछ `azd ai agent doctor --local-only` स्थानापन्न मानहरूसँग।

### स्टेजिङमा डिप्लोय गर्नुहोस्

`deploy-staging` मा चल्छ `staging` वातावरण, एक पटकमा एउटा (`cancel-in-progress: false`, त्यसैले नयाँ रनले डिप्लोयमेन्ट बीचमै काट्नुको सट्टा पर्खन्छ)। यसले OIDC प्रयोग गरेर साइन इन गर्छ, त्यसपछि:

```bash
azd config set auth.useAzCliAuth true
azd env new staging --subscription "$AZURE_SUBSCRIPTION_ID" --location "$AZURE_LOCATION" --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT "$FOUNDRY_PROJECT_ENDPOINT"
azd deploy --no-prompt
azd ai agent show "$SERVICE" -o json
```

`azd env new` नयाँ रनरमा चल्छ, त्यसैले कार्यप्रवाहले एजेन्टका सबै मानहरू सेट गर्छ `azure.yaml` लाई चाहिन्छ: टेनेन्ट, प्रोजेक्ट endpoint र ID, मोडेल डिप्लोयमेन्ट, र भेक्टर स्टोर। कार्यप्रवाहले `show` आउटपुटलाई यहाँको फाइलमा लेख्छ `$RUNNER_TEMP` र संस्करण तथा स्थिति मात्र प्रिन्ट गर्छ। स्थिति यस्तो हुनुपर्छ `active`। त्यसपछि स्मोक केसहरू ठ्याक्कै त्यही संस्करणमा चल्छन्।

डिप्लोय गर्नुअघि कार्यप्रवाहले सुनिश्चित गर्छ कि `azure.yaml` एजेन्टको `.agentignore`मा सूचीबद्ध छ। azd ले प्याकेज गर्छ `azure.yaml` तपाईंले बहिष्कृत नगरेसम्म कोडसँगै, र उत्पादनको कामले सम्पादन गर्छ `azure.yaml` रनरको कार्यस्थानमा। बहिष्करण नगरेमा, रुटिङ परिवर्तनले प्याकेज परिवर्तन गरी नयाँ संस्करण सिर्जना गर्ने थियो।

### उत्पादनमा प्रवर्द्धन गर्नुहोस्

`promote-production` समीक्षकको प्रतीक्षा गर्छ। समीक्षकले पुस गरेको केही घण्टापछि स्वीकृति दिन सक्छ, त्यसैले काम सुरुमा यो जाँच गर्छ: यदि `main` यो रनले निर्माण गरेको commit भन्दा नयाँ commit छ भने, यो रोकिन्छ। त्यसको सट्टा नयाँ रन स्वीकृत गर्नुहोस्। त्यसपछि:

1. **उत्पादनले अहिले उपलब्ध गराइरहेको संस्करण पत्ता लगाउनुहोस्.** नयाँ रनरमा एजेन्टका लागि azd स्थिति हुँदैन, त्यसैले कामले endpoint ले कुन संस्करण उपलब्ध गराउँछ भनेर Foundry REST API लाई सोध्छ। 404 को अर्थ यो पहिलो रिलिज हो।
2. **उत्पादनलाई त्यो संस्करणमा पिन गर्नुहोस्.** संस्करण चयनकर्ताले अन्यथा नभनेसम्म endpoint ले सबैभन्दा नयाँ संस्करण पछ्याउँछ, र `azd deploy` चयनकर्ता लागू गर्छ `azure.yaml`। त्यसैले कामले हालको संस्करणका लागि १०० प्रतिशत नियम लेख्छ `azure.yaml`, त्यसपछि चलाउँछ `azd ai agent endpoint update "$SERVICE" --force --no-prompt` र नतिजा जाँच्छ `azd ai agent endpoint show "$SERVICE" -o json`। नयाँ संस्करण सिर्जना हुँदैन।
3. **उम्मेदवार डिप्लोय गर्नुहोस्.** `azd deploy --no-prompt` नयाँ संस्करण सिर्जना गर्छ। उत्पादनले अझै पनि पिन गरिएको संस्करण उपलब्ध गराउँछ।
4. **उम्मेदवारको स्मोक परीक्षण गर्नुहोस्** संस्करणमा पिन गरिएको सत्रमार्फत। पिन गरिएको सत्रले यसको कम्प्युट चल्दासम्म उम्मेदवारमै रहन्छ। निष्क्रिय समयसीमा पुगेपछि (पूर्वनिर्धारित रूपमा १५ मिनेट) यो endpoint को संस्करणमा फर्कन्छ।
5. **प्रवर्द्धन गर्नुहोस्.** उम्मेदवारका लागि १०० प्रतिशत नियम लेख्नुहोस् र `endpoint update` फेरि चलाउनुहोस्।
6. **पुष्टि गर्नुहोस्.** सत्रबिनाको नयाँ अनुरोध प्रवर्द्धन गरिएको संस्करणबाटै आउनुपर्छ। प्रतिक्रियाले संस्करण यहाँ देखाउँछ `agent_reference.version`.
7. **क्लाइन्टहरूले देख्ने तरिकाले फेरि स्मोक परीक्षण गर्नुहोस्**, संस्करणबिना।
8. **असफलतामा पूर्ववत् गर्नुहोस्.** प्रवर्द्धनपछि कुनै चरण असफल भएमा, कामले फेरि अघिल्लो संस्करण पिन गर्छ। यसले उम्मेदवारलाई कहिल्यै मेटाउँदैन। हेर्नुहोस् [rollback.md](rollback.md).

तीनवटा कुरा महत्त्वपूर्ण छन्, र यस पाठको पुनःचलाइमा ती सबै देखिए:

- चयनकर्ता शाब्दिक मान हो। azd ले विस्तार गर्दैन `${VAR}` भित्र `agentEndpoint`, त्यसैले कामले रनरको कार्यस्थानमा फाइल सम्पादन गर्छ। यो सम्पादन कहिल्यै commit हुँदैन।
- चयनकर्ताले १०० प्रतिशतमा एउटा मात्र नियम स्वीकार्छ। दुई नियममा विभाजन गर्दा HTTP 400 त्रुटि आयो, त्यसैले टेम्प्लेटहरूले सबै ट्राफिक एउटै संस्करणमा पठाउँछन्।
- पहिलो रिलिजलाई गेट गर्न सकिँदैन। पिन गर्न केही हुँदैन, र पूर्वनिर्धारित चयनकर्ताले सबैभन्दा नयाँ संस्करण उपलब्ध गराउँछ। स्वीकृति र स्टेजिङको स्मोक परीक्षणले अझै पनि सुरक्षा दिन्छ।

## चरण ६: मूल्याङ्कनका आधारमा पुल अनुरोधहरू जाँच्नुहोस्

`evaluate-agent.yml` मा दुईवटा काम छन्।

**`offline-checks`** हरेक पुल अनुरोधका लागि चल्छ, fork बाट आएका अनुरोधसमेत। यसले एजेन्टका परीक्षण चलाउँछ, स्मोक केसहरू प्रमाणीकरण गर्छ, मूल्याङ्कन परिभाषामा एउटा एजेन्ट लक्ष्य र कम्तीमा एउटा मूल्याङ्कनकर्ता छ कि छैन जाँच्छ, र डेटासेट खाली भएमा, कुनै पङ्क्तिमा `query`नभएमा, वा `MAX_ROWS` भन्दा बढी पङ्क्ति भएमा असफल हुन्छ। यसले कुनै टोकन खर्च गर्दैन।

**`live-eval`** यी सबै कुरा सत्य हुँदा मात्र चल्छ: रिपोजिटरी चर `AGENT_EVAL_ENABLED` हो, `true`पुल अनुरोध यही रिपोजिटरीबाट आएको हो, ड्राफ्ट होइन, र लेखक Dependabot होइन। Fork र Dependabot का पुल अनुरोधले कुनै गोप्य मान वा OIDC टोकन पाउँदैनन्, त्यसैले तिनले यो काम कहिल्यै चलाउँदैनन्। यो कामले:

1. पुल अनुरोधको कोडलाई **अस्थायी एजेन्टका रूपमा** नाम दिएर डिप्लोय गर्छ `<agent>-pr<number>-<run id>`, रनरको प्रतिलिपिमा सेवाको नयाँ नाम राखेर `azure.yaml`। हरेक पुल अनुरोधले आफ्नै कोड परीक्षण गर्छ र वास्तविक एजेन्टलाई छुँदैन।
2. अस्थायी एजेन्टको स्मोक परीक्षण गर्छ। पाँचवटा कम लागतका अनुरोधले मूल्याङ्कनमा निर्णायकका टोकन खर्च गर्नुअघि डिप्लोयमेन्टले काम गर्छ भन्ने प्रमाणित गर्छन्।
3. रनसँग अद्वितीय नाम भएको मूल्याङ्कन दर्ता गर्छ, सुरु गर्छ र पर्खन्छ:

   ```bash
   azd ai eval create "$EVAL_NAME" --from-file azure.eval.yaml --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run start --eval "$EVAL_NAME" --path azure.eval.yaml --name "$EVAL_NAME" --no-wait --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run show "$RUN_ID" --eval "$EVAL_NAME" --path azure.eval.yaml --wait --fail-on "pass-rate=0.8" --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   ```

4. निर्माण गर्छ **प्रमाण** आर्टिफ्याक्ट `evals/evidence.jq`, काममा सारांश तालिका लेख्छ, र गेट असफल भएमा जाँच असफल गराउँछ।
5. असफलता वा रद्द हुँदा पनि सधैँ मूल्याङ्कन र अस्थायी एजेन्ट मेटाउँछ:

   ```bash
   azd ai eval delete "$EVAL_NAME" --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
   azd ai agent delete "$SERVICE" --force --no-prompt
   ```

### उत्तीर्ण दर कसरी काम गर्छ

`--fail-on "pass-rate=0.8"` उत्तीर्ण भएका पङ्क्तिहरूलाई कुल पङ्क्तिले भाग गर्छ। असफल, त्रुटि भएका र छोडिएका सबै पङ्क्ति रनको विरुद्धमा गनिन्छन्, त्यसैले एउटा बिग्रिएको पङ्क्तिले एउटा गलत उत्तरजत्तिकै असर गर्छ।

मा रहेको परिभाषाले `evals/azure.eval.yaml` अन्तर्निर्मित `builtin.relevance` मूल्याङ्कनकर्ता प्रयोग गर्छ, जसले हरेक उत्तरलाई १ देखि ५ सम्म अङ्क दिन्छ। मूल्याङ्कनकर्ताको सीमा पूरा भएमा पङ्क्ति उत्तीर्ण हुन्छ; तपाईंले `initializationParameters.threshold`सेट नगरेसम्म यो सीमा ३ हुन्छ। पुनःचलाइले प्रति-मूल्याङ्कनकर्ता सीमा लागू भएको पुष्टि गर्‍यो। निर्णायक मोडेल `MODEL_DEPLOYMENT`बाट आउँछ, त्यसैले रनलाई अर्को डिप्लोयमेन्ट चाहिँदैन।

पुनःचलाइमा दुईवटा कुराले समय लिए:

- **प्रतिक्रियालाई नक्साङ्कन गर्नुहोस् `{{sample.output_text}}`.** पूर्वनिर्धारित नक्साङ्कनले पठाउँछ `sample.output_items`, जसले एजेन्टले होस्ट गरिएको MCP उपकरण चलाएका पङ्क्तिहरूमा त्रुटि दिन्छ। त्रुटि भएका पङ्क्ति उत्तीर्ण दरको विरुद्धमा गनिन्छन्।
- **पहिलो रनका लागि मूल्याङ्कनको नाम प्रयोग गर्नुहोस्, ID होइन.** `azd ai eval run start` लाई चाहिन्छ `--eval <name>` र `--path`। नयाँ रनरको `create` ले सधैँ नयाँ मूल्याङ्कन समूह बनाउँछ, त्यसैले हरेक रनको आफ्नै नाम हुन्छ र त्यसलाई मेटाइन्छ।

### निकास कोडहरू

Learn का अनुसार गुणस्तर सीमा उल्लङ्घन र सञ्चालनसम्बन्धी असफलता दुवैमा आदेशले 1 फर्काउँछ। पुनःचलाइमा, azd 1.40.2 र `azure.ai.evaluations` 1.0.0-beta.2 ले गुणस्तर उल्लङ्घनमा **2** र **1** सञ्चालनसम्बन्धी त्रुटिमा फर्कायो। कार्यप्रवाहले कुनै पनि शून्येतर निकास कोडलाई असफलता मान्छ, त्यसैले यो भिन्नतामा निर्भर हुँदैन। तपाईंका आफ्नै स्क्रिप्टले पनि त्यसै गर्नुपर्छ।

### प्रमाणमा के समावेश हुन्छ

कच्चा निर्यातमा एजेन्टका पूरा जवाफहरू, रिपोर्टको लिङ्क र प्रयोगकर्ताको नाम हुन्छ, त्यसैले कार्यप्रवाहले यसलाई कहिल्यै अपलोड गर्दैन। `evals/evidence.jq` यसले स्वीकृत सूचीमा परेका कुराहरू मात्र प्रतिलिपि गर्छ: गेटका सेटिङहरू, रनको स्थिति र गणनाहरू, टोकनको प्रयोग, र प्रत्येक पङ्क्तिका लागि क्वेरी, एजेन्टको संस्करण, मूल्याङ्कनकर्ता, स्कोर, थ्रेसहोल्ड, लेबल र ३०० वर्णमा काटिएको निर्णायकको कारण। कारणमा जवाफका केही शब्दहरू उद्धृत हुन सक्छन्, त्यसैले यस आर्टिफ्याक्टलाई संवेदनशील मान्नुहोस्। यो १४ दिनसम्म राखिन्छ। सफाइ चरणमा कच्चा फाइलहरू मेटाइन्छन्।

### गेट आफैँ चलाउनुहोस्

CI मा विश्वास गर्नुअघि, परिनियोजित एजेन्टमा गेट चलाउनुहोस्। `evals/azure.eval.yaml` लक्ष्य बनाउँछ `dev-onboarding`.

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

बाट `<run-id>` आउटपुट `run start` गेटको एक्जिट कोड पास गर्नुहोस् `--arg gate_exit`. `export.json` यसमा पूरा जवाफहरू र रिपोर्टको लिङ्क हुन्छ, त्यसैले यसलाई git-ignore गरिएको छ। काम सकिएपछि यसलाई मेटाउनुहोस्। PowerShell मा, प्रतिस्थापन गर्नुहोस् `"$FOUNDRY_PROJECT_ENDPOINT"` सँग `$env:FOUNDRY_PROJECT_ENDPOINT` र प्रयोग गर्नुहोस् `cd lesson-13-agent-cicd\evals`.

### विकल्पहरू (बीटा)

Learn ले यसबारे पनि वर्णन गर्छ `microsoft/ai-agent-evals` GitHub Action (`v3-beta`)जसले एजेन्टका आईडीहरू लिन्छ `name:version`। यो **बीटा**, यो परिवर्तन भइरहने ट्याग हो, र यो पाठमा यसलाई चलाइएको छैन। तपाईंले यसलाई अपनाउनुभयो भने, यहाँका अन्य सबै एक्शनजस्तै समीक्षित कमिटमा पिन गर्नुहोस्।

### Evals API बारे टिप्पणी

OpenAI Python SDK ले OpenAI प्लेटफर्मको Evals API बहिष्कृत गरिएको सूचना देखाउँछ, र बन्द हुने मिति ३० नोभेम्बर २०२६ बताउँछ। यो पाठका मूल्याङ्कन रनहरू १० डिसेम्बर २०२६ मा पनि सफल भए, र `azd ai eval` तथा GitHub Action का Learn पृष्ठहरूले, त्यही दिन जाँच गर्दा, बहिष्करणबारे उल्लेख गर्दैनन्। यो पाठले `azd ai eval`प्रयोग गर्छ, जुन Learn ले पाइपलाइनका लागि दस्तावेज गरेको मार्ग हो। निर्माण गर्नुअघि [स्रोतहरू](#sources) मा भएका Learn पृष्ठहरू फेरि पढ्नुहोस्, र परिवर्तनहरूमा ध्यान दिनुहोस्।

## शाखा सुरक्षा

सुरक्षित गर्नुहोस् `main` मा **सेटिङहरू** > **शाखाहरू** (वा नियमसमूहमा):

- मर्ज गर्नुअघि पुल अनुरोध अनिवार्य गर्नुहोस्, र Code Owners बाट स्वीकृति अनिवार्य गर्नुहोस्। एउटा `CODEOWNERS` प्रविष्टि थप्नुहोस् `.github/workflows/` ताकि कार्यप्रवाहमा हुने परिवर्तनहरूलाई पाइपलाइनका मालिकहरूको समीक्षा आवश्यक होस्।
- स्थिति जाँचहरू अनिवार्य गर्नुहोस् **अफलाइन जाँचहरू** र **पुल अनुरोधको एजेन्टको मूल्याङ्कन गर्नुहोस्**.
- मर्ज गर्नुअघि शाखाहरू अप टु डेट हुनुपर्ने बनाउनुहोस्।
- फोर्स पुश र मेटाउने कार्यहरू रोक्नुहोस्।

आवश्यक काम जुन **छोडिएको** भनी देखाउँछ `Success` र मर्ज रोक्दैन। यसरी फोर्क पुल अनुरोधहरू, ड्राफ्ट पुल अनुरोधहरू र सेट नगरिएको `AGENT_EVAL_ENABLED` लाइभ गेटबाट पार हुन्छन्। फोर्कबाट आएका योगदानका लागि, परिवर्तन समीक्षा गर्नुहोस्, त्यसपछि शाखालाई आफ्नो भण्डारमा पुश गर्नुहोस् ताकि पुल अनुरोध त्यही भण्डारबाट आएको होस् र गेट चलेको होस्। हराइरहेको `AGENT_EVAL_ENABLED` लाई गेट पास भएको नभई बन्द गरिएको गेटका रूपमा लिनुहोस्।

## लागत नियन्त्रण

| उपाय | टेम्प्लेटहरूले यसलाई कसरी प्रयोग गर्छन् |
| --- | --- |
| मार्ग फिल्टरहरू | दुवै कार्यप्रवाह एजेन्ट, मूल्याङ्कन, स्मोक केस वा कार्यप्रवाह फाइल परिवर्तन हुँदा मात्र चल्छन्। |
| समवर्तीता | मूल्याङ्कनले एउटै पुल अनुरोधको पुरानो रन रद्द गर्छ। परिनियोजनका कामहरू भने पालोमा रहन्छन्, त्यसैले परिनियोजन बीचमै कहिल्यै रोकिँदैन। |
| छोड्ने नियमहरू | ड्राफ्ट पुल अनुरोध, फोर्क पुल अनुरोध र Dependabot पुल अनुरोधले लाइभ काम कहिल्यै सुरु गर्दैनन्। |
| स्विच | लाइभ काम बन्द रहन्छ जबसम्म `AGENT_EVAL_ENABLED` छ `true`. |
| पङ्क्तिको सीमा | `MAX_ROWS` (25) कुनै टोकन खर्च हुनुअघि अफलाइन काम असफल हुन्छ। |
| सानो डेटासेट | पाँच पङ्क्तिको मूल्याङ्कनमा निर्णायकका लगभग १० देखि १२ हजार टोकन प्रयोग भए र ५० देखि ७५ सेकेन्ड लाग्यो। |

निर्णायकका कलहरू परिनियोजनको प्रति-मिनेट टोकन कोटामा गनिन्छन्, त्यसैले एकैपटक दुई पुल अनुरोधको मूल्याङ्कन गर्दा सानो परिनियोजनमा HTTP 429 आउन सक्छ। यस्तो भए CI का लागि छुट्टै परिनियोजन प्रयोग गर्नुहोस्। सफाइ चरणअघि रनर बन्द भयो भने अस्थायी एजेन्ट र मूल्याङ्कन बाँकी रहन्छन्। समय-समयमा बाँकी वस्तुहरू हटाउनुहोस्: एजेन्टहरूको नाम `<agent>-pr<number>-<run id>`हुन्छ, मूल्याङ्कनहरूको नाम `pr<number>-<run id>-<attempt>`हुन्छ। मूल्याङ्कन मेटाउँदा त्यसले पढेको डेटासेट मेटिँदैन: यो पाठका आदेशहरू फेरि चलाएपछि, `eval-data-<timestamp>` सँग मेल खाने पङ्क्तिहरू भएका `evals/dataset.jsonl` नामका डेटासेटहरू परियोजनामा अझै थिए, त्यसैले ती पनि हटाउनुहोस् (हेर्नुहोस् [सफा गर्नुहोस्](#clean-up))। उत्पादनको निरन्तर मूल्याङ्कन [पाठ १२](../lesson-12-production-monitoring/README.md).

## फिर्ता गर्नुहोस्

`rollback.md` रनबुक हो। छोटकरीमा: रोलब्याक भनेको रुटिङ परिवर्तन हो, पुनः परिनियोजन होइन। एन्डपोइन्टलाई पछिल्लो राम्रो संस्करणमा पिन गर्नुहोस् `azd ai agent endpoint update`मार्फत, त्यसपछि कुन संस्करणले जवाफ दिइरहेको छ भनी प्रमाणित गर्नुहोस्। खराब संस्करण हतारमा नमेट्नुहोस्। Learn ले स्पष्ट रूपमा भन्छ—मेटाउनु रोलब्याक होइन।

## पाइपलाइनलाई अझ सुरक्षित बनाउनुहोस्

| अभ्यास | कारण |
| --- | --- |
| हरेक एक्शनलाई पूर्ण कमिट SHA मा पिन गर्नुहोस्, र अन्त्यमा टिप्पणीमा संस्करण उल्लेख गर्नुहोस् | ट्यागहरू परिवर्तन भइरहन्छन्। जोखिममा परेको ट्याग तपाईंको अनुमतिसहित पाइपलाइनमा चल्छ। |
| Dependabot लाई पिनहरू अद्यावधिक गर्न दिनुहोस् | तलको स्निपेट हेर्नुहोस्। यसले SHA र टिप्पणी दुवैलाई सँगसँगै अद्यावधिक गर्छ। |
| एक्शनका लागि पूर्ण-लम्बाइको कमिट SHA अनिवार्य गर्ने भण्डार नीति सक्रिय गर्नुहोस् | त्यसपछि प्लेटफर्मले समीक्षामा भर पर्नुको सट्टा पिन नगरिएको एक्शन अस्वीकार गर्छ। |
| `permissions: {}` माथि, त्यसपछि प्रत्येक काममा | कुनै कामले आफूले मागेको बाहेक केही पाउँदैन। `id-token: write` Azure मा साइन इन गर्ने कामहरूमा मात्र देखिन्छ। |
| `persist-credentials: false` चेकआउट गर्दा | कामको टोकन चेकआउट गरिएको भण्डारमा बाँकी रहँदैन। |
| कहिल्यै प्रयोग नगर्नुहोस् `pull_request_target` पुल अनुरोधको कोडसँग | यो गोप्य जानकारीसहित चल्छ। यी टेम्प्लेटहरूले प्रयोग गर्छन् `pull_request`. |
| कहिल्यै नराख्नुहोस् `${{ github.event.* }}` पाठलाई भित्र `run:` | विश्वास नगरिएका शीर्षक र शाखाका नामहरू शेल कोड बन्छन्। तिनलाई यसमार्फत पास गर्नुहोस् `env:`. |
| कहिल्यै छाप्नुहोस् `azd env get-values` वा कच्चा `azd ai agent show` आउटपुट | तिनमा आईडी र एन्डपोइन्टहरू हुन्छन्। तपाईंलाई चाहिने दुईवटा फिल्ड मात्र छाप्नुहोस्। |
| स्टेप `env:` ब्लकमा आईडी नराख्नुहोस् | GitHub ले स्टेपका `env:` मानहरू लगको माथि छाप्छ, त्यसैले टेम्प्लेटहरूले रन आईडीहरूलाई फाइलमार्फत पास गर्छन् `$RUNNER_TEMP`. |
| परिवर्तनहरू समीक्षा गर्नुहोस् `.github/workflows/` Code Owners मार्फत | एउटै भण्डारभित्रको पुल अनुरोधले Azure पहुँच पाउने कार्यप्रवाह सम्पादन गर्न सक्छ। `evaluation` वातावरणको स्वीकृति दोस्रो नियन्त्रण हो। |

Dependabot ले कार्यप्रवाहहरू यहाँ मात्र पढ्छ `.github/workflows/`त्यसैले पहिले टेम्प्लेटहरू प्रतिलिपि गर्नुहोस्। यसलाई यस रूपमा सुरक्षित गर्नुहोस् `.github/dependabot.yml`:

```yaml
version: 2
updates:
  - package-ecosystem: github-actions
    directory: /
    schedule:
      interval: weekly
```

## समस्या समाधान

| लक्षण | कारण | समाधान |
| --- | --- | --- |
| `azure/login` यस त्रुटिसहित असफल हुन्छ `AADSTS70021`, मिल्दो फेडरेटेड पहिचान रेकर्ड छैन | कामको OIDC विषयसँग फेडरेटेड प्रमाणपत्र छैन। `environment:` प्रयोग गर्ने कामहरूले वातावरण विषय प्रयोग गर्छन्, र `azd pipeline config` त्यस्ता विषयहरू सिर्जना गर्दैन। | का लागि प्रमाणपत्र थप्नुहोस् `repo:<owner>/<repo>:environment:<name>` ([चरण ३](#add-the-environment-credentials)). |
| `azure/login` आईडी टोकन प्राप्त गर्न सक्दैन | काममा छैन `id-token: write`. | अनुमति त्यही काममा मात्र थप्नुहोस्। |
| `azd deploy` वा `azd ai agent delete` प्राधिकरण त्रुटिसहित असफल हुन्छ (सामान्यतया HTTP 403) | पहिचानसँग परियोजनामा Foundry User वा Contributor भूमिका छैन। | परियोजनाको दायरामा दुवै भूमिका तोक्नुहोस्। |
| `azd ai agent show` नयाँ azd वातावरणमा असफल हुन्छ | `show` ले ती मानहरू पढ्छ जुन `azd deploy` ले azd वातावरणमा लेख्छ, र नयाँ रनरमा सुरुमा ती मानहरू हुँदैनन्। | चलाउनुहोस् `show` पछि `azd deploy` एउटै काममा। `azd ai agent endpoint show` नयाँ वातावरणमा काम गर्छ। |
| `azd ai agent doctor` (बिनाको `--local-only`) मा असफल हुन्छ **होस्ट गरिएका एजेन्टहरू सक्रिय छन्** | एजेन्ट अझै त्यो परियोजनामा परिनियोजित गरिएको छैन। | चलाउनुहोस् `azd deploy`। पाइपलाइनले मात्र प्रयोग गर्छ `--local-only` परिनियोजन गर्नुअघि। |
| "नयाँ कमिट आएको छ भने रोक्नुहोस्" | तपाईंले पुरानो रन स्वीकृत गर्नुभयो वा फेरि चलाउनुभयो। | सबैभन्दा नयाँ रन स्वीकृत गर्नुहोस्। रोलब्याक भनेको फेरि पिन गर्नु हो, फेरि चलाउनु होइन ([rollback.md](rollback.md)). |
| स्मोक केस असफल हुन्छ `contains_any` | या त वास्तविक रिग्रेसन भएको छ, या शब्दावली परिवर्तन भएको छ। | कामको लगमा जवाफ पढ्नुहोस्, उही केस आफ्नो ल्यापटपबाट चलाउनुहोस् ([चरण २](#step-2-replay-the-smoke-cases))त्यसपछि निर्देशनहरू सच्याउनुहोस् वा मिल्ने शब्दहरू बढाउनुहोस्। |
| मूल्याङ्कनमा छन् `errored` पङ्क्तिहरू | पूर्वनिर्धारित जवाफ म्यापिङले टुल-कल पङ्क्तिहरूमा त्रुटि दिन्छ। | म्याप गर्नुहोस् `response` मा `{{sample.output_text}}`. |
| `azd ai eval run start --eval <id>` असफल हुन्छ | पहिलो रनमा मूल्याङ्कनको नाम र `--path`. | चाहिन्छ। कार्यप्रवाहले गरेजस्तै नाम पास गर्नुहोस्। |
| गेट स्टेपले 2 एक्जिट गर्छ | गुणस्तरको उल्लङ्घन (हेर्नुहोस् [एक्जिट कोडहरू](#exit-codes)). | कामको सारांश तालिका पढ्नुहोस्, त्यसपछि एजेन्ट वा थ्रेसहोल्ड सच्याउनुहोस्। |
| `azd ai eval` एक्सटेन्सनको स्थिति पढ्न नसकिएको चेतावनी दिन्छ | `delete` azd परियोजनाबाहिर चल्यो। यो चेतावनी हानिरहित छ। | यसलाई बेवास्ता गर्नुहोस्। मूल्याङ्कन मेटिएको छ भनी जाँच्नुहोस्। |
| मूल्याङ्कनमा HTTP 429 आउँछ | निर्णायक परिनियोजनको कोटा सकिएको छ। | पर्खनुहोस् र फेरि चलाउनुहोस्, कोटा बढाउनुहोस्, वा CI का लागि छुट्टै परिनियोजन प्रयोग गर्नुहोस्। |
| "No tests/test_*.py" त्रुटि | एजेन्टमा युनिट टेस्टहरू छैनन्। | टेस्टहरू थप्नुहोस्। टेस्ट नभएको पाइपलाइनले कुनै कुरा जाँच्दैन। |
| बाँकी रहेका एजेन्टको नाम `<agent>-pr<number>-<run id>` | सफाइ चरण चलेन। | तिनलाई Foundry पोर्टलमा मेटाउनुहोस्। |

## सफाइ गर्नुहोस्

अभ्यासका लागि वास्तविक पाइपलाइन बनाउनुभएको छ भने, तपाईंले सिर्जना गरेका वस्तुहरू हटाउनुहोस्:

```bash
azd ai agent delete dev-onboarding --force --no-prompt
azd ai eval delete dev-onboarding-pr-gate --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
az ad app delete --id <client-id>
```

पहिलो आदेशले `dev-onboarding` सेवा अन्तर्गतको एजेन्ट मेटाउँछ `azure.yaml` ले सबै संस्करणसहित वर्णन गर्छ। यसलाई एजेन्ट फोल्डरमा चलाउनुहोस्: azd ले सेवा नाम खोज्छ `azure.yaml`मा, त्यसैले सेवा नामभन्दा फरक एजेन्ट नाम अस्वीकार हुन्छ। थप्नुहोस् `--version <number>` एउटा संस्करण मेटाउन। `azd ai eval delete` ले मूल्याङ्कन र त्यसका रनहरू हटाउँछ, त्यसले पढेको डेटासेट होइन। नाम भएका डेटासेटहरू `eval-data-<timestamp>` जसका पङ्क्तिहरू तपाईंको `evals/dataset.jsonl` सँग मेल खान्छन्, परियोजनामा रहन्छन्, त्यसैले तिनलाई पनि सूचीबद्ध गरेर मेटाउनुहोस्। डेटासेट आदेशहरू छुट्टै Beta एक्सटेन्सनबाट आउँछन्, र `azure.ai.dataset` ले [पाठ ९](../lesson-9-agent-optimizer/README.md#clean-up) यसलाई कसरी स्थापना गर्ने, आदेशहरू, र प्रिफिक्सका आधारमा मेटाउनुअघि डेटासेटका पङ्क्तिहरू किन जाँच्ने भन्ने देखाउँछ। त्यसपछि **सेटिङहरू** > **वातावरणहरू** मा भएका वातावरणहरू र `AGENT_EVAL_ENABLED` भेरिएबल मेटाउनुहोस्, अनि प्रतिलिपि गरिएका कार्यप्रवाहहरू हटाउनुहोस्। एप दर्ता मेटाउँदा यसका फेडरेटेड प्रमाणपत्रहरू हट्छन्।

## के प्रमाणित गरिएको छ

१० डिसेम्बर २०२६ मा azd 1.40.2, `azure.ai.agents` 1.3.1 र `azure.ai.evaluations` 1.0.0-beta.2 (**बीटासँग जाँच गरिएको**).

**लाइभ चलाउनुहोस्** फाल्तु Microsoft Foundry परियोजनामा, कार्यप्रवाहहरूले चलाउने आदेशहरू विकासकर्ता पहिचान प्रयोग गरी हातैले चलाएर:

- पाठ ४ को `azure.yaml` लाई स्क्र्याच फोल्डरमा अपनाएर `azd ai agent init --template`सहित, त्यसपछि `azd deploy --no-prompt`.
- पाँचवटा स्मोक केसहरू (५ मध्ये ५ सफल भए), दुवै यसमा रहेको रनर स्क्रिप्टमार्फत [चरण २](#step-2-replay-the-smoke-cases) र यसमा रहेको सामान्य अनुरोधका रूपमा [`rollback.md`](rollback.md), bash र PowerShell दुवैमा।
- एन्डपोइन्टलाई एउटा संस्करणमा पिन गर्ने, नयाँ संस्करण परिनियोजन गर्ने, त्यसलाई प्रवर्द्धन गर्ने, सेवा दिइएको संस्करण जाँच्ने `agent_reference.version`मार्फत, रोलब्याक गर्ने, र `azd ai agent delete --version`.
- को `.agentignore` परिवर्तन: पाठ ४ को आफ्नै `.agentignore`, `azd package` ले राख्छ `azure.yaml` कोड प्याकेजमा। `azure.yaml` लाई हटाएर संस्करण चयनकर्ता परिवर्तन गरी फेरि चलाउँदा `azd deploy --no-prompt` नयाँ संस्करण सिर्जना भएन।
- मूल्याङ्कन गेट: `create`, `run start`, `run show --wait --fail-on`, `run output export`, र `delete`, प्रमाण फिल्टर, प्रति-मूल्याङ्कनकर्ता थ्रेसहोल्ड र एक्जिट कोडहरूसहित।
- प्रति-पुल-अनुरोध अस्थायी एजेन्ट कार्यप्रवाह, सफाइ प्रक्रियासहित।
- `azd ai agent doctor --local-only` (७ सफल, ० असफल, ८ छोडिएका).

**अफलाइन जाँच गरियो:** `tests/test_agent_cicd.py` दुवै कार्यप्रवाह पार्स गर्छ र पिनहरू, अनुमतिहरू, ट्रिगरहरू, स्मोक परीक्षणका केसहरू, मूल्याङ्कन फाइलहरू, प्रमाण फिल्टर, र यो README मा भएका आदेश तथा फ्ल्यागहरू जाँच गर्छ। `actionlint` ShellCheck 1.7.12 ले कुनै पनि टेम्प्लेटमा समस्या देखाएन।

**चलाइएको छैन:**

- GitHub-होस्ट गरिएको कार्यप्रवाह रन, त्यसैले वातावरणका अनुमोदनहरू, रनरबाट OIDC साइन-इन, काम अनुमोदनको प्रतीक्षामा हुँदा समवर्ती व्यवहार, र आर्टिफ्याक्ट अपलोड परीक्षण गरिएका छैनन्।
- `azd pipeline config` र `az ad app federated-credential create`तिनका विवरणहरू help पाठ र azd स्रोतबाट लिइएका हुन्।
- यो `microsoft/ai-agent-evals` एक्शन।
- Azure भूमिकाहरूको न्यूनतम सेट। रि-प्लेमा विकासकर्ता पहिचान प्रयोग गरिएको थियो।
- एजेन्ट मेटाउँदा यसको Entra एजेन्ट पहिचान पनि हट्छ कि हट्दैन।
- स्टेजिङ र उत्पादनका लागि छुट्टाछुट्टै परियोजनाहरू। रि-प्लेमा दुवै चरणका लागि एउटै परियोजना प्रयोग गरिएको थियो।

## स्रोतहरू

- [CI सेटअप गर्नुहोस्/Azure Developer CLI मार्फत होस्ट गरिएका एजेन्टहरूका लागि CD](https://learn.microsoft.com/azure/foundry/agents/how-to/set-up-ci-cd-cli) (पूर्वावलोकन)
- [CI सेटअप गर्नुहोस्/होस्ट गरिएको एजेन्टका लागि CD](https://learn.microsoft.com/azure/foundry/agents/quickstarts/set-up-cicd-hosted-agent)
- [GitHub Action मा मूल्याङ्कन कसरी चलाउने](https://learn.microsoft.com/azure/foundry/how-to/evaluation-github-action) (पूर्वावलोकन)
- [azd CLI मार्फत एजेन्ट मूल्याङ्कन चलाउनुहोस्](https://learn.microsoft.com/azure/foundry/observability/how-to/azure-developer-cli-evaluation) (पूर्वावलोकन)
- [Microsoft Foundry मूल्याङ्कन एक्स्टेन्सनको परिचय](https://learn.microsoft.com/azure/developer/azure-developer-cli/extensions/foundry-evaluations-extension)
- [Azure Developer CLI मार्फत होस्ट गरिएका एजेन्टहरूलाई उत्पादनमा प्रवर्द्धन गर्नुहोस्](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-production)
- [होस्ट गरिएका एजेन्टहरू व्यवस्थापन गर्नुहोस्](https://learn.microsoft.com/azure/foundry/agents/how-to/manage-hosted-agent)
- [Microsoft Foundry मा एजेन्ट विकास जीवनचक्र](https://learn.microsoft.com/azure/foundry/agents/concepts/development-lifecycle)
- [Foundry Agent Service मा होस्ट गरिएका एजेन्टहरू](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [मोडेल अवकाश तालिका](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [OpenID Connect मार्फत GitHub Actions बाट Azure मा प्रमाणीकरण गर्नुहोस्](https://learn.microsoft.com/azure/developer/github/connect-from-azure-openid-connect)
- [CI/CD पाइपलाइनहरूका लागि Azure Developer CLI को समर्थनबारे जान्नुहोस्/CD पाइपलाइनहरू](https://learn.microsoft.com/azure/developer/azure-developer-cli/configure-devops-pipeline)
- [azd 1.40.2 का संस्करण टिपोटहरू](https://github.com/Azure/azure-dev/releases/tag/azure-dev-cli_1.40.2)
- [OpenID Connect मार्फत सुरक्षा सुदृढीकरणबारे](https://docs.github.com/en/actions/security-for-github-actions/security-hardening-your-deployments/about-security-hardening-with-openid-connect)
- [डिप्लोयमेन्टका लागि वातावरणहरू व्यवस्थापन गर्ने](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments)
- [सुरक्षित प्रयोगसम्बन्धी सन्दर्भ](https://docs.github.com/en/actions/reference/security/secure-use)
- [Dependabot मार्फत आफ्ना actions अद्यावधिक राख्ने](https://docs.github.com/en/code-security/dependabot/working-with-dependabot/keeping-your-actions-up-to-date-with-dependabot)
- [काम कार्यान्वयन नियन्त्रण गर्न सर्तहरू प्रयोग गर्ने](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-jobs-with-conditions)
- [`JFolberth/ai-smoketest`](https://github.com/JFolberth/ai-smoketest) र [`microsoft/ai-agent-evals`](https://github.com/microsoft/ai-agent-evals)

## अर्का चरणहरू

- रिलिजपछि एजेन्टको निगरानी गर्नुहोस्: [पाठ १२: उत्पादन निगरानी](../lesson-12-production-monitoring/README.md).
- अर्को रिलिजअघि एजेन्टका ट्रेसहरूबाट एजेन्टलाई सुधार्नुहोस्: [पाठ ९: Agent Optimizer](../lesson-9-agent-optimizer/README.md).
- एजेन्टमा निर्धारित काम चलाउनुहोस्: [पाठ १०: रुटिनहरू](../lesson-10-routines/README.md).
- एजेन्टलाई मेमोरी र सीपहरू दिनुहोस्: [पाठ १४: मेमोरी र सीपहरू](../lesson-14-memory-and-skills/README.md).
- डिप्लोयमेन्टलाई नै पुनरावलोकन गर्नुहोस्: [पाठ ४](../lesson-4-agentdeployment/README.md) र [पाठ ५](../lesson-5-hosted-agents-production/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**अस्वीकरण**:
यो दस्तावेज़ AI अनुवाद सेवा [Co-op Translator](https://github.com/Azure/co-op-translator) प्रयोग गरेर अनुवाद गरिएको हो। हामी सही हुन प्रयास गर्छौं, तर कृपया जानकार हुनुस् कि स्वचालित अनुवादमा त्रुटिहरू वा अशुद्धताहरू हुन सक्छन्। मूल दस्तावेज़ यसको मूल भाषामा आधिकारिक स्रोत मानिनुपर्छ। महत्वपूर्ण जानकारीका लागि व्यावसायिक मानव अनुवाद सिफारिस गरिन्छ। यस अनुवादको प्रयोगबाट उत्पन्न कुनै पनि गलत बुझाइ वा त्रुटिको लागि हामी जिम्मेवार छैनौं।
<!-- CO-OP TRANSLATOR DISCLAIMER END -->