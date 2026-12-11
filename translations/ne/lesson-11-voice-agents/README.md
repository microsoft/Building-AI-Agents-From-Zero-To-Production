# पाठ ११: Foundry voice agents मार्फत आफ्नो agent लाई आवाज दिनुहोस्

> **स्थिति (१० डिसेम्बर २०२६ मा Microsoft Learn सँग जाँच गरिएको).** Microsoft Foundry **voice agents
> सामान्य रूपमा उपलब्ध छन् (GA)**. तिनका केही पक्ष अझै **पूर्वावलोकनमा**: GPT-Live voice agents
> (`sub_protocol: live`), उक्त `microsoft-realtime-flash-1` मोडेल, SIP bindings, टेलिफोनी अभियानहरू,
> कलपछिको डेलिभरी, inline subagents र WebRTC। यो पाठमा GA मार्ग मात्र प्रयोग गरिएको छ र प्रत्येक
> पूर्वावलोकन सुविधालाई चिनाइएको छ। *पूर्वावलोकन* भन्नाले सेवा-स्तर सम्झौता नहुने, सुविधाहरू परिवर्तन हुन सक्ने र Microsoft ले
> उत्पादनमा प्रयोग गर्न सिफारिस नगर्ने भन्ने हो।

> **के प्रमाणित गरिएको छ.** १० डिसेम्बर २०२६ मा अस्थायी Foundry परियोजनामा प्रत्यक्ष चलाइएको:
> `azd ai agent init --kind prompt-voice` (azd 1.40.2, `azure.ai.agents` 1.3.1)द्वारा व्यवस्थापित
> voice agent सिर्जना गर्ने, र `voice_client.py` सहित `--text` र `--wav` (अभिवादन, tool call, transcript र अडियो
> फर्किने). **पूरा गरी चलाइएको छैन:** `azd deploy` सम्म (अन्तिम खण्ड हेर्नुहोस्), माइक्रोफोन क्लाइन्ट,
> hosted-wrapper मार्ग र playground। अफलाइन परीक्षणहरू Azure खाता नचाहिने गरी CI मा चल्छन्।

मा [पाठ २](../lesson-2-agent-development/README.md) तपाईंले text agents बनाउनुभयो। धेरै वास्तविक प्रयोगकर्ताहरू
टाइप गर्न चाहँदैनन्: उनीहरू हात खाली राखेर कुरा गर्न र एक सेकेन्डभन्दा कम समयमा जवाफ सुन्न चाहन्छन्। एउटा **voice agent**
ले ठ्याक्कै यही गर्छ। यस पाठमा तपाईं एउटा agent एउटै `azd` आदेशले बनाउनुहुन्छ, डिप्लोय गर्नुहुन्छ र त्यससँग
Python बाट कुराकानी गर्नुहुन्छ **माइक्रोफोनबिना**.

## तपाईंले के सिक्नुहुनेछ

- voice agent तपाईंले पहिले बनाएका text agents भन्दा कसरी फरक हुन्छ।
- एउटा चलाउने दुई तरिका: **व्यवस्थापित** (Foundry ले सबै कुरा होस्ट गर्छ) वा **hosted wrapper** (तपाईंको कोडले
  जवाफहरू बनाउँछ).
- realtime model, आवाज, turn detection र transcription सेटिङहरूले के गर्छन्।
- क्लाइन्ट WebSocket मार्फत कसरी जडान हुन्छ र कुराकानीमा देखिने घटनाहरूको क्रम।
- टाइप गरिएको पाठ वा रेकर्ड गरिएको अडियो फाइलद्वारा परीक्षण गर्ने तरिका, र (वैकल्पिक रूपमा) माइक्रोफोनद्वारा।
- विलम्बता, लागत, क्षेत्र र सुरक्षाका आधारभूत कुरा।

## पूर्वापेक्षाहरू

1. [पाठ २](../lesson-2-agent-development/README.md) (तपाईंलाई agent, निर्देशन र tool के हुन् भन्ने थाहा छ).
2. voice agents उपलब्ध भएको क्षेत्रमा Microsoft Foundry परियोजना (हेर्नुहोस्
   [समर्थित क्षेत्रहरू](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#supported-regions)
   र आफ्नो परियोजनाको **Models** पृष्ठ).
3. परियोजनामा **Foundry User** भूमिका (यसले तपाईंलाई agents बनाउन र चलाउन दिन्छ).
4. Azure CLI मा साइन इन गरिएको (`az login`), **Azure Developer CLI (`azd`) 1.37.0 वा पछिल्लो** सहित
   `azure.ai.agents` एक्सटेन्सन **1.0.0 वा पछिल्लो** (यो पाठ azd 1.40.2 र extension 1.3.1 प्रयोग गरेर चलाइएको थियो), र
   **Python 3.12 वा पछिल्लो**.
5. **लागतसम्बन्धी टिप्पणी.** Voice agents ले realtime model इनपुट र आउटपुटका लागि शुल्क लिन्छन् (अडियो टोकनहरू), बोली
   transcript का लागि पहिचान, र तपाईंले थप्ने फोन वा avatar सुविधाहरू। छोटो परीक्षण कुराकानीको
   लागत केही सेन्ट हुन्छ; सत्र खुला छोड्दा हुँदैन। हेर्नुहोस्
   [आवाजमा आधारित agents को मूल्य निर्धारण](https://learn.microsoft.com/azure/foundry/agents/concepts/voice-agent-pricing).

पाठको फोल्डरबाट Python सेटअप गर्नुहोस्:

```powershell
cd lesson-11-voice-agents
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

```bash
cd lesson-11-voice-agents
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

---

## १. Voice agent कि text agent?

एउटा **voice agent** Foundry agent हो जसको रनटाइम प्रत्यक्ष **बोली-देखि-बोली** सत्र हुन्छ,
अनुरोध र जवाफ होइन। अडियो एउटै खुला जडानमार्फत दुवै दिशामा प्रवाहित हुन्छ। Foundry ले सत्र
मार्फत चलाउँछ **Voice Live**, बोली पहिचान गर्ने सेवा, **पालो व्यवस्थापन** (अर्थात्
तपाईंले बोल्न कहिले रोक्नुभयो भन्ने थाहा पाउने), मोडेल र बोली संश्लेषण।

| | Text agent (पाठ २) | Voice agent |
|---|---|---|
| इनपुट र आउटपुट | पाठ, एउटा अनुरोध र एउटा जवाफ | दुवै दिशामा प्रवाहित हुने अडियो (पाठ पनि चल्छ) |
| जडान | HTTPS (Responses API) | प्रत्येक कुराकानीका लागि एउटा WebSocket |
| पालो कहिले सकिन्छ भनेर कसले निर्धारण गर्छ | तपाईं (तपाईं सन्देश पठाउनुहुन्छ) | सेवा (turn detection) |
| के प्रयोगकर्ताले बीचमै रोक्न सक्छ? | सक्दैन | सक्छ (बीचमै बोल्नु) |
| परीक्षण गर्नुहोस् `azd ai agent invoke` | सक्छ | **सक्दैन.** यो voice client होइन। यस पाठको playground वा Voice Live client प्रयोग गर्नुहोस् |
| अन्तर्क्रिया मोड | परिवर्तन गर्न सकिने | **सिर्जना गर्दा नै तय हुने.** बदल्न अर्को agent सिर्जना गर्नुहोस् |

दुई **वास्तुकलाहरू** छन्। तपाईंले छानेको मोडेलअनुसार सेवाले एउटा छान्छ:

| वास्तुकला | प्रवाह | यो अवस्थामा छान्नुहोस् |
|---|---|---|
| **नेटिभ speech-to-speech** (realtime model) | अडियो इनपुट, मोडेल, अडियो आउटपुट | तपाईं सबैभन्दा प्राकृतिक र न्यूनतम विलम्बताको कुराकानी चाहनुहुन्छ। यस पाठमा यही प्रयोग हुन्छ |
| **क्रमिक** | बोली पहिचान, text model, बोली संश्लेषण | तपाईंलाई text model, transcription माथि पूर्ण नियन्त्रण वा Azure voices चाहिन्छ र बढी विलम्बता स्वीकार्य छ |

## २. व्यवस्थापित कि hosted wrapper?

| विकल्प | तपाईंको तर्क कहाँ चल्छ | स्थिति | कहिले प्रयोग गर्ने |
|---|---|---|---|
| **व्यवस्थापित voice agent** (`kind: prompt-voice`, `modelType: managed`) | Foundry। कोड वा कन्टेनर चाहिँदैन, **आफ्नै मोडेल डिप्लोय गर्नुपर्दैन** | GA | निर्देशन र tools मात्र पर्याप्त छन्। **यो पाठ** |
| आफ्नै मोडेलसहितको व्यवस्थापित voice agent (`modelType: self_deployed`) | तपाईंले सिर्जना गरेको deployment मा Foundry | GA | तपाईंले आफ्नै deployment प्रयोग गर्नुपर्छ (कोटा, अनुपालन वा क्रमिक text model) |
| **Hosted voice wrapper** (`conversationEngine: { type: hosted_agent }`) | तपाईंको होस्ट गरिएको agent ([पाठ ४](../lesson-4-agentdeployment/README.md)) जवाफको पाठ बनाउँछ; voice wrapper ले बोली थप्छ | Learn लेख हेर्नुहोस्: यसका केही अंश पूर्वावलोकनमा छन् | तपाईंको तर्कलाई framework वा निजी डेटामा पहुँचजस्ता अनुकूलित कोड चाहिन्छ |

दुवै व्यवस्थापित विकल्पमा क्लाइन्टको अनुभव समान हुन्छ। hosted wrapper ले एउटैमा दुई सेवा थप्छ
`azure.yaml` (होस्ट गरिएको लक्ष्य र त्यसलाई देखाउने voice wrapper `conversationEngine`)। यस पाठले
यसलाई डिप्लोय गर्दैन; यहाँबाट सुरु गर्नुहोस्
[Learn को चरणबद्ध मार्गदर्शिका](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-voice-agent-cli).

## ३. कुराकानीलाई आकार दिने सेटिङहरू

| सेटिङ | यसले के गर्छ | यस पाठमा |
|---|---|---|
| **मोडेल** (`model.id`) | realtime speech model। `modelType: managed`मा, **सेवाले** यसलाई होस्ट गर्छ | `gpt-realtime-2.1` |
| **आवाज** (`voice`, वा `audio.output.voice`) | agent को आवाज कस्तो सुनिन्छ। Azure का मानक voices जस्तै `en-US-AvaNeural` | `en-US-AvaNeural` |
| **Turn detection** (`audio.input.turnDetection`) | बोल्ने व्यक्तिले कहिले बोल्न सक्यो भन्ने। पूर्वनिर्धारित रूपमा चालू। प्रकारहरूमा `server_vad` (मौनतामा आधारित), `semantic_vad` र Azure का semantic प्रकारहरू | पूर्वनिर्धारित |
| **Transcription** (`audio.input.transcription`) | कल गर्ने व्यक्तिले भनेको पाठ, लग र प्रदर्शनका लागि। एउटा मोडेलको *नाम* जस्तै `azure-speech`, deployment होइन | पूर्वनिर्धारित |
| **अभिवादन** (`greeting`) | सत्र सुरु हुँदा agent ले भन्ने कुरा | टेम्प्लेट |
| **निर्देशनहरू** | आवाजका निर्देशनहरू छोटा हुन्छन्: व्यक्तित्व, परिवेश ("कलमा"), शैली, लक्ष्य, सुरक्षा सीमाहरू | हेर्नुहोस् `azure.yaml` |
| **Tools** (`tools`) | agent ले चलाउन सक्ने फङ्सनहरू। तपाईंको क्लाइन्टले `function` tool चलाएर नतिजा फर्काउँछ | `get_onboarding_checklist` |
| **अडियो फर्म्याट** | पूर्वनिर्धारित रूपमा 24 kHz, 16-bit mono PCM | उस्तै |

खोल्नुहोस् `azure.yaml` यस फोल्डरमा। तपाईंले माथि सेट गर्नुभएको सबै कुरा कोडबिनाको एउटै सेवा ब्लक हो।
Learn मा उन्नत क्षेत्रहरूको पूर्ण सूची छ
[voice agent कन्फिगर गर्नुहोस्](https://learn.microsoft.com/azure/foundry/agents/how-to/configure-voice-agent).

> **मोडेलको सेवानिवृत्ति तालिका खुला राखेर मोडेल छान्नुहोस्.** Realtime models का लागि प्रकाशित
> तालिका हुन्छ। १० डिसेम्बर २०२६ मा Learn मा `gpt-realtime` (2025-08-28) २ मार्च २०२७ मा सेवानिवृत्त हुने (विकल्प
> `gpt-realtime-2.1`), `gpt-realtime-mini` १५ जुन २०२७ मा (विकल्प `gpt-realtime-2.1-mini`) र
> `gpt-live-1` १० सेप्टेम्बर २०२७ मा (विकल्प `gpt-live-1.1`)। `azd` सहायतामा अझै
> `gpt-realtime` लाई पूर्वनिर्धारित देखाइएको छ, त्यसैले यो पाठले `gpt-realtime-2.1` स्पष्ट रूपमा सेट गर्छ। जाँच गर्नुहोस्
> [मोडेल सेवानिवृत्ति तालिका](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
> बनाउनुअघि। text agents का लागि पाठ्यक्रमको नीति `gpt-5.1` realtime models मा लागू हुँदैन। ती
> आफ्नै मितिहरू भएका छुट्टै model परिवार हुन्।

## ४. Voice agent सिर्जना र डिप्लोय गर्नुहोस्

`azd ai agent init --kind prompt-voice` ले तपाईंका लागि manifest बनाउँछ। यस repository मा Dev Buddy का निर्देशन, अभिवादन र tool सहितको
नतिजा पहिल्यै समावेश छ, त्यसैले तपाईं `init` छोडेर `azure.yaml` जस्ताको तस्तै प्रयोग गर्न सक्नुहुन्छ।
के `init` बनाउँछ हेर्न, खाली अस्थायी फोल्डरमा चलाउनुहोस्:

```powershell
azd ai agent init --kind prompt-voice --agent-name dev-onboarding-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural
```

```bash
azd ai agent init --kind prompt-voice --agent-name dev-onboarding-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural
```

यो आदेशले `kind: prompt-voice`, `modelType: managed`, `model.id` र `voice`लेख्छ। `--voice`
फ्ल्याग केवल **नयाँ** voice agents का लागि हो: पछि आवाज बदल्न `azure.yaml`सम्पादन गर्नुहोस्। ध्यान दिनुहोस्, `init` मा
अवस्थित परियोजनाविरुद्ध चलाउँदा परियोजनाको endpoint पनि `azure.yaml`मा लेखिन्छ। आफ्नो वास्तविक
endpoint भएको त्यो फाइल commit नगर्नुहोस्।

यस पाठको agent डिप्लोय गर्न, प्रतिलिपि गर्नुहोस् `azure.yaml` खाली फोल्डरमा, अनि चलाउनुहोस् `azd ai agent init`
र आफ्नो परियोजना छान्नुहोस्, वा पहिले नै भएको परियोजनातर्फ संकेत गर्नुहोस्। तलका चरणहरू तपाईं
फोल्डरभित्र हुनुहुन्छ भन्ने मान्यतामा आधारित छन्, जसको `azure.yaml` ले `dev-onboarding-voice` सेवा र azd वातावरण परिभाषित गर्छ:

```powershell
azd provision
azd deploy dev-onboarding-voice
azd ai agent show dev-onboarding-voice --output json
azd ai agent endpoint show dev-onboarding-voice --output json
```

```bash
azd provision
azd deploy dev-onboarding-voice
azd ai agent show dev-onboarding-voice --output json
azd ai agent endpoint show dev-onboarding-voice --output json
```

`azd provision` परियोजना अझै बनेको छैन भने मात्र आवश्यक हुन्छ; पहिले नै भएको परियोजना पुनःप्रयोग गर्दा,
यसलाई छोड्नुहोस्। endpoint को आउटपुटमा खोज्नुहोस् `endpoints.voice` को अन्त्यमा रहेको `/endpoint/protocols/voice?api-version=v1`.
त्यो voice protocol को WebSocket ठेगाना हो।

## ५. माइक्रोफोनबिना Python बाट जडान गर्नुहोस्

`voice_client.py` Foundry SDK प्रयोग गरेर तपाईंको agent सँग Voice Live WebSocket खोल्छ
(`azure-ai-projects` 2.11.0, `project.voice_agents.realtime.connect`) र आफ्नै साइन-इन प्रयोग गर्छ
(`DefaultAzureCredential`)। यसलाई परियोजनाको endpoint र agent को नाम मात्र चाहिन्छ:

```powershell
$env:FOUNDRY_PROJECT_ENDPOINT = "<project-endpoint>"
$env:VOICE_AGENT_NAME = "dev-onboarding-voice"
python voice_client.py --text "What should I do on day two?" --save-audio reply.wav
```

```bash
export FOUNDRY_PROJECT_ENDPOINT="<project-endpoint>"
export VOICE_AGENT_NAME="dev-onboarding-voice"
python voice_client.py --text "What should I do on day two?" --save-audio reply.wav
```

क्लाइन्टले अभिवादन छाप्छ, तपाईंको प्रश्न चलाउँछ, कुनै tool call आएमा स्थानीय रूपमा जवाफ दिन्छ र transcript छाप्छ,
फर्किएको अडियोको मात्रा, पहिलो अडियो आउन लागेको समय र प्राप्त घटना प्रकारहरू देखाउँछ। रेकर्ड गरिएको
प्रश्नलाई माइक्रोफोनबाट आएको जस्तो सुनाउन, 24 kHz, 16-bit, mono WAV फाइल दिनुहोस् `--wav question.wav`; क्लाइन्टले
त्यसलाई वास्तविक समयको गतिमा प्रवाह गर्छ र turn detection ले तपाईंले बोल्न रोक्नुभएको थाहा पाओस् भनेर एक सेकेन्डको मौनता थप्छ।

### घटनाहरूको क्रम

तपाईंले प्रोटोकल कण्ठ गर्नुपर्दैन, तर क्रम थाहा हुँदा समस्या पत्ता लगाउन मद्दत गर्छ:

| चरण | घटना (अन्यथा उल्लेख नभएसम्म सर्भरबाट क्लाइन्टतर्फ) | अर्थ |
|---|---|---|
| 1 | `session.created`, `session.updated` | तपाईंको agent का सेटिङसहित सत्र खुल्यो |
| 2 | `response.created`, त्यसपछि `response.output_audio.delta` र `response.output_audio_transcript.*` | अभिवादन बज्छ |
| 3 | `conversation.item.create` र `response.create` (क्लाइन्टबाट सर्भरतर्फ) | तपाईंले टाइप गरिएको पालो पठाउनुहुन्छ। अडियो हुँदा यसको सट्टा `input_audio_buffer.append` प्रयोग गर्नुहोस् |
| 4 | `input_audio_buffer.speech_started` / `speech_stopped` | Turn detection ले तपाईं बोल्न सुरु र बन्द गर्नुभएको देख्यो (अडियो मात्र) |
| 5 | `conversation.item.input_audio_transcription.completed` | तपाईंले भनेको कुरा |
| 6 | `response.function_call_arguments.done` | Agent ले तपाईंको tool चाहन्छ। तपाईं जवाफ दिनुहुन्छ `function_call_output` वस्तु र `response.create` |
| 7 | `response.output_audio.delta` (धेरै), `response.output_audio_transcript.done` | बोलिएको जवाफ, आइपुग्नेबित्तिकै बजाउन मिल्ने साना खण्डहरूमा |
| 8 | `response.done` | पालो सकियो। `status` हो `completed`, वा किन होइन भन्ने बताउँछ |

सबै कुरा एउटै WebSocket मा JSON पाठ हो; अडियो भित्र base64 रूपमा हुन्छ `delta`.
त्यही घटनाहरू हुन्, त्यसैले SDK ले तिनलाई टाइप गरिएका वस्तुका रूपमा उपलब्ध गराउँछ।

## ६. वैकल्पिक: माइक्रोफोन प्रयोग गर्नुहोस्

`voice_mic.py` तपाईंको माइक्रोफोनबाट एजेन्टमा अडियो पठाउँछ र जवाफ बजाउँछ, बीचमै बोल्दा (तपाईं बोल्न थाल्नुभयो भने,
पालोमा रहेको अडियो हटाइन्छ)। एजेन्टले आफ्नै आवाज नसुनोस् भनेर हेडसेट प्रयोग गर्नुहोस्।

```powershell
pip install -r requirements-mic.txt
python voice_mic.py
```

```bash
pip install -r requirements-mic.txt
python voice_mic.py
```

> यो चरण **वैकल्पिक छ र यस पाठ्यक्रममा परीक्षण गरिएको छैन** : परीक्षण मेसिनमा अडियो हार्डवेयर थिएन। यदि
> यसले अपेक्षाअनुसार काम गरेन भने, Foundry पोर्टलको प्लेग्राउन्डमा उही एजेन्ट परीक्षण गर्नुहोस् (**निर्माण गर्नुहोस् > एजेन्टहरू >** तपाईंको एजेन्ट **> खोल्नुहोस्
> प्लेग्राउन्डमा**) ग्राहकको समस्या र एजेन्टको समस्या छुट्याउन।

## ७. विलम्बता, लागत, क्षेत्रहरू र सुरक्षा

- **विलम्बता.** प्राकृतिक कुराकानीका लागि पहिलो अडियो एक सेकेन्डभन्दा निकै कम समयमा आउनुपर्छ। क्लाइन्टले छाप्छ
  *पहिलो अडियोसम्मको समय*. उपकरण कलले यसमा समय थप्छ, त्यसैले उपकरणहरू छिटो राख्नुहोस् र बीचको प्रतिक्रिया प्रयोग गर्नुहोस् (छोटो
  "एकछिन पर्खनुहोस्") ढिलो हुनेहरूका लागि। चरणबद्ध संरचनाले प्रत्येक चरणमा एउटा अतिरिक्त हप थप्छ।
- **लागत.** शुल्कहरू अडियो टोकन र वाक् सेवाहरूका आधारमा लाग्छन्, त्यसैले लामो समयसम्म मौन रहेको सत्रमा पनि
  लागत लाग्छ। अब आवश्यक नपर्ने सत्रहरू बन्द गर्नुहोस्। `response.done` घटनामा अनुमानित लागत समावेश हुन सक्छ, जुन
  क्लाइन्टले छाप्छ। यसलाई अनुमानका रूपमा लिनुहोस्, बिलका रूपमा होइन।
- **क्षेत्रहरू र मोडेलहरू.** उपलब्धता परियोजनाको क्षेत्र, मोडेल, आवाज र सदस्यतामा निर्भर गर्छ।
  पोर्टलको **मोडेलहरू** पृष्ठ हेर्नुहोस्, यो पाठ मात्र होइन।
- **सुरक्षा.** वेब पृष्ठ वा मोबाइल एपमा कहिल्यै कुञ्जी वा टोकन नराख्नुहोस्। Python क्लाइन्टले यसबाट लगइन गर्छ
  तपाईंको Microsoft Entra ID पहिचान। ब्राउजर एपले छोटो समयका लागि मान्य हुने प्रमाणपत्र प्राप्त गर्नुपर्छ **तपाईंको आफ्नै
  ब्याकएन्डबाट**, जसले पहिचान र Foundry User भूमिका राख्छ। पूरा अडियो वा प्रतिलिपिहरू लग नगर्नुहोस्:
  आवाजले व्यक्तिको पहिचान गर्न सक्छ, त्यसैले `.gitignore` बहिष्कार गर्छ `*.wav`.
- **सुरक्षा उपायहरू.** एजेन्टले पासवर्ड वा टोकन माग्नु हुँदैन भनेर आफ्नो निर्देशनमा भन्नुहोस्, जसरी यो
  पाठले गरेको छ, र पाठ ५ मा जस्तै सामग्री-सुरक्षा नीति थप्नुहोस् [पाठ ५](../lesson-5-hosted-agents-production/README.md).

## ८. सफाइ गर्नुहोस्

```powershell
azd ai agent delete dev-onboarding-voice --force
```

```bash
azd ai agent delete dev-onboarding-voice --force
```

थप्नुहोस् `--force` किनभने सक्रिय वा हालैका सत्रहरू भएको एजेन्ट अन्यथा मेटिने छैन। स्थानीय
`reply.wav` फाइलहरू। यदि `azd` तपाईंका लागि छुट्टै परियोजना बनाएको छ भने, `azd down` यसले मेटाउँछ **पूरै स्रोत
समूह**: साझा परियोजनामा यो कहिल्यै नचलाउनुहोस्।

## समस्या समाधान

| लक्षण | कारण | समाधान |
|---|---|---|
| `azd ai agent invoke` यसले आवाजमा कुराकानी सुरु गर्न सक्दैन भन्छ | आवाज एजेन्टहरू पाठ एजेन्ट होइनन् | प्रयोग गर्नुहोस् `voice_client.py` वा प्लेग्राउन्ड |
| `Setup problem: Set FOUNDRY_PROJECT_ENDPOINT` | चल (variable) हराइरहेको छ | यसलाई परियोजनाको endpoint मा सेट गर्नुहोस् (सहित `/api/projects/<project>`) |
| `Could not get an access token` | लगइन गरिएको छैन | चलाउनुहोस् `az login` |
| `403` वा जडान गर्दा अनुमति त्रुटि आउँछ | भूमिका छैन | अनुरोध गर्नुहोस् **Foundry User** परियोजनामा |
| डिप्लोय गर्दा मोडेल वा आवाज अस्वीकृत हुन्छ | तपाईंको क्षेत्रमा उपलब्ध छैन | पोर्टलको **मोडेलहरू** पृष्ठमा अर्को मोडेल वा आवाज, वा अर्को क्षेत्र चयन गर्नुहोस् |
| `needs 24 kHz, 16-bit, mono PCM` | गलत WAV ढाँचा | `ffmpeg -i input.wav -ar 24000 -ac 1 -sample_fmt s16 question.wav` |
| एजेन्टले अडियोबिना काम सकाउँछ | अडियो आउटपुट मोडालिटी हटाइएको छ | राख्नुहोस् `outputModalities` पूर्वनिर्धारित रूपमा वा समावेश गर्नुहोस् `audio` |
| तपाईंले भनेको कुराको प्रतिलिपि छैन | लिप्यन्तरण बन्द गरिएको छ | सेट गर्नुहोस् `audio.input.transcription.model` लाई `azure-speech` |
| एजेन्टले आफ्नै जवाफ दिइरहन्छ | स्पिकरको आवाज माइक्रोफोनमा पुग्छ | हेडसेट लगाउनुहोस् |
| `Timed out waiting for the agent` | ढिलो उपकरण वा क्षमता | बढाउनुहोस् `--timeout`, उपकरण जाँच गर्नुहोस् |

## के परीक्षण गरिएको छ

प्रत्यक्ष रूपमा जाँच गरियो, `azure-ai-projects` 2.11.0 र व्यवस्थित मोडेलसहित `gpt-realtime-2.1` (कुनै मोडेल
तपाईंको आफ्नै डिप्लोयमेन्ट आवश्यक थिएन):

- **`azd ai agent init`** सहित `--kind prompt-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural`
  यहाँ प्रयोग गरिएको manifest को ढाँचा तयार गर्‍यो (`modelType: managed`, `model.id`, माथिल्लो तहको `voice`)। यसले लेख्छ
  तपाईंको वास्तविक परियोजना endpoint उत्पन्न गरिएको `azure.yaml`मा, त्यसैले त्यो फाइल commit नगर्नुहोस्।
- **`azd deploy`** manifest स्वीकार गर्‍यो र "Deploying voice agent" सम्म पुग्यो, तर परीक्षण मेसिनमा यसले
  तीन पटक असफल भयो `AzureDeveloperCLICredential: exit status 1`: ढिलो `az` टोकन अनुरोधले
  azd को छोटो लगइन समयसीमाभन्दा बढी समय लियो। त्यसको सट्टा हामीले Python SDK प्रयोग गरेर उही एजेन्ट संस्करण सिर्जना गर्‍यौँ
  (`agents.create_version` उही मोडेल, निर्देशन, अभिवादन र उपकरणसहित)। यो त्रुटि देखिएमा,
  पहिले सक्रिय पार्नुहोस् `az account get-access-token`, त्यसपछि फेरि प्रयास गर्नुहोस्। यो पाठ्यक्रमले azd मार्फत सफल डिप्लोयमेन्ट भएको पुष्टि गरेन।
- **`--text "What should I do on day two?"`**: अभिवादन अडियोका रूपमा आयो (करिब ९ सेकेन्डमा)एजेन्टले कल गर्‍यो
  `get_onboarding_checklist` सहित `{"day": 2}`, तीनवटा वस्तु फेरि पढ्यो र करिब १४ सेकेन्डको अडियो स्ट्रिम गर्‍यो
  प्रतिलिपिसहित। उपकरण कलसमेत गणना गर्दा पहिलो अडियो आउन ०.७८ सेकेन्ड लाग्यो। करिब १२० वटा घटना, मुख्यतः
  `response.output_audio_transcript.delta`, `response.output_audio.delta`,
  `response.function_call_arguments.delta` र `response.output_item.added`। सेवाले करिब
  यो पालोका लागि ०.०१३ USD (अनुमान).
- **`--wav`** २४ kHz मोनो फाइल वास्तविक समयमा स्ट्रिम गर्दा: एजेन्टले जवाफ दियो र उपकरण कल गर्‍यो
  (पहिलो अडियो १.५ सेकेन्डमा आयो), तर क्लाइन्टले छाप्यो `Heard: (nothing)`, त्यसैले इनपुटको प्रतिलिपि आएन
  त्यो पटक। तपाईंको आफ्नै बोलीको प्रतिलिपिलाई अपुष्ट मान्नुहोस्।
- सफाइ: एजेन्ट force प्रयोग गरेर मेटाइयो र त्यसपछि गरिएको सूचीकरणमा कुनै एजेन्ट बाँकी देखिएन।

## स्रोतहरू

- [द्रुत सुरुवात: आवाजमा आधारित prompt एजेन्ट सिर्जना गर्नुहोस्](https://learn.microsoft.com/azure/foundry/agents/quickstarts/prompt-voice-agent)
- [आवाज एजेन्ट कन्फिगर गर्नुहोस्](https://learn.microsoft.com/azure/foundry/agents/how-to/configure-voice-agent)
- [Microsoft Foundry का एजेन्टहरू (आवाज एजेन्टहरू, सामान्य उपलब्धता र पूर्वावलोकन सुविधाहरू)](https://learn.microsoft.com/azure/foundry/agents/overview)
- [होस्ट गरिएको आवाज एजेन्ट डिप्लोय गर्नुहोस्](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-voice-agent-cli)
- [आवाजमा आधारित एजेन्टहरूको मूल्य निर्धारण](https://learn.microsoft.com/azure/foundry/agents/concepts/voice-agent-pricing)
- [समर्थित क्षेत्रहरू र सीमाहरू](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions)
- [मोडेलको सेवा-समाप्ति तालिका](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)

## अर्को चरणहरू

- फर्कनुहोस् [पाठ २: एजेन्टहरू निर्माण गर्नुहोस्](../lesson-2-agent-development/README.md).
- अर्को, [पाठ १२: उत्पादनमा एजेन्टहरू निगरानी गर्नुहोस्](../lesson-12-production-monitoring/README.md)। आवाज
  जडान विलम्बताजस्ता चार्टहरूका लागि Application Insights आवश्यक पर्छ।

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**अस्वीकरण**:
यो दस्तावेज़ AI अनुवाद सेवा [Co-op Translator](https://github.com/Azure/co-op-translator) प्रयोग गरेर अनुवाद गरिएको हो। हामी सही हुन प्रयास गर्छौं, तर कृपया जानकार हुनुस् कि स्वचालित अनुवादमा त्रुटिहरू वा अशुद्धताहरू हुन सक्छन्। मूल दस्तावेज़ यसको मूल भाषामा आधिकारिक स्रोत मानिनुपर्छ। महत्वपूर्ण जानकारीका लागि व्यावसायिक मानव अनुवाद सिफारिस गरिन्छ। यस अनुवादको प्रयोगबाट उत्पन्न कुनै पनि गलत बुझाइ वा त्रुटिको लागि हामी जिम्मेवार छैनौं।
<!-- CO-OP TRANSLATOR DISCLAIMER END -->