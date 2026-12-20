# Somo la 11: Mpe wakala wako sauti kwa kutumia mawakala wa sauti wa Foundry

> **Hali (imethibitishwa dhidi ya Microsoft Learn tarehe 10 Desemba 2026).** Mawakala wa sauti wa **Microsoft Foundry
> zinapatikana kwa ujumla (GA)**. Baadhi ya vipengele vinavyohusiana nazo bado viko katika **hali ya onyesho la kukagua**: mawakala wa sauti wa GPT-Live
> (`sub_protocol: live`), `microsoft-realtime-flash-1` muundo, miunganisho ya SIP, kampeni za simu,
> uwasilishaji baada ya simu, mawakala wadogo wa ndani, na WebRTC. Somo hili linatumia njia ya GA pekee na linabainisha kila kipengele cha
> hali ya onyesho la kukagua. *Onyesho la kukagua* inamaanisha hakuna makubaliano ya kiwango cha huduma, vipengele vinaweza kubadilika, na Microsoft
> haipendekezi kwa matumizi ya uzalishaji.

> **Yaliyothibitishwa.** Iliendeshwa moja kwa moja tarehe 10 Desemba 2026 dhidi ya mradi wa majaribio wa Foundry:
> `azd ai agent init --kind prompt-voice` (azd 1.40.2, `azure.ai.agents` 1.3.1), kuunda wakala wa sauti unaosimamiwa, na
> kwa `voice_client.py` na `--text` na `--wav` (salamu, mwito wa zana, manukuu na sauti
> nyuma). **Haikuendeshwa:** `azd deploy` hadi kukamilika (tazama sehemu ya mwisho), kiteja cha maikrofoni, njia ya kifungashio kilichopangishwa na mazingira ya majaribio. Majaribio ya nje ya mtandao huendeshwa kwenye CI bila akaunti ya Azure.
> Mazingira ya majaribio na mazingira ya kuchezea. Majaribio ya nje ya mtandao huendeshwa kwenye CI bila akaunti ya Azure.

Katika [Somo la 2](../lesson-2-agent-development/README.md) uliunda mawakala wa maandishi. Watumiaji wengi halisi hawataki
kuandika: wanataka kuzungumza bila kutumia mikono na kusikia jibu kwa chini ya sekunde moja. Wakala wa **sauti**
hufanya hivyo hasa. Katika somo hili utaunda mmoja kwa `azd` amri moja, utampeleka, na kufanya
mazungumzo naye kutoka Python **bila maikrofoni**.

## Utajifunza nini

- Jinsi wakala wa sauti anavyotofautiana na mawakala wa maandishi uliowaunda awali.
- Njia mbili za kumtumia: **unasimamiwa** (Foundry hupangisha kila kitu) au **kifungashio kilichopangishwa** (msimbo wako
  ndio hutengeneza majibu).
- Kazi ya modeli ya wakati halisi, sauti, utambuzi wa zamu na mipangilio ya unukuzi.
- Jinsi kiteja kinavyounganisha kupitia WebSocket, na mpangilio wa matukio unayoona kwenye mazungumzo.
- Jinsi ya kufanya majaribio kwa maandishi uliyoyaandika au faili ya sauti iliyorekodiwa, na (kwa hiari) kwa kutumia maikrofoni.
- Mambo ya msingi kuhusu ucheleweshaji, gharama, eneo na usalama.

## Mahitaji ya awali

1. [Somo la 2](../lesson-2-agent-development/README.md) (unajua wakala, maagizo na zana ni nini).
2. Mradi wa Microsoft Foundry katika eneo ambako mawakala wa sauti wanapatikana (tazama
   [maeneo yanayotumika](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#supported-regions)
   na ukurasa wa **Miundo** wa mradi wako).
3. Jukumu la **Mtumiaji wa Foundry** kwenye mradi (linakuruhusu kuunda na kuita mawakala).
4. Umeingia kwenye Azure CLI (`az login`), **Azure Developer CLI (`azd`) 1.37.0 au ya baadaye** pamoja na kiendelezi
   `azure.ai.agents` cha **1.0.0 au ya baadaye** (somo liliendeshwa kwa azd 1.40.2 na kiendelezi 1.3.1), na
   **Python 3.12 au ya baadaye**.
5. **Dokezo kuhusu gharama.** Mawakala wa sauti hutozwa kwa ingizo na matokeo ya modeli ya wakati halisi (tokeni za sauti), utambuzi wa
   matamshi kwa ajili ya unukuzi, na vipengele vyovyote vya simu au avatari utakavyoongeza. Mazungumzo mafupi ya majaribio
   hugharimu senti chache; kuacha kipindi wazi hakugharimu. Tazama
   [Bei za mawakala wanaotegemea sauti](https://learn.microsoft.com/azure/foundry/agents/concepts/voice-agent-pricing).

Sanidi Python kutoka kwenye folda ya somo:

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

## 1. Wakala wa sauti au wakala wa maandishi?

Wakala wa **sauti** ni wakala wa Foundry ambaye mazingira yake ya utekelezaji ni kipindi hai cha **mazungumzo ya sauti hadi sauti** badala ya
ombi na jibu. Sauti hutiririka pande zote mbili kupitia muunganisho mmoja ulio wazi. Foundry huendesha
kipindi kupitia **Voice Live**, huduma inayoshughulikia utambuzi wa matamshi, **mabadilishano ya zamu** (yaani kujua
wakati unapoacha kuzungumza), modeli na usanisi wa sauti.

| | Wakala wa maandishi (Somo la 2) | Wakala wa sauti |
|---|---|---|
| Ingizo na matokeo | Maandishi, ombi moja na jibu moja | Sauti hutiririka pande zote mbili (maandishi pia hufanya kazi) |
| Muunganisho | HTTPS (Responses API) | WebSocket moja kwa kila mazungumzo |
| Nani huamua zamu inaisha lini | Wewe (unatuma ujumbe) | Huduma (utambuzi wa zamu) |
| Je, mtumiaji anaweza kukatiza? | Hapana | Ndiyo (kuingilia mazungumzo) |
| Jaribu kwa `azd ai agent invoke` | Ndiyo | **Hapana.** Hiki si kiteja cha sauti. Tumia mazingira ya majaribio au kiteja cha Voice Live kama kile cha somo hili |
| Hali ya mwingiliano | Inaweza kubadilishwa | **Huwekwa wakati wa kuunda.** Ili kubadilisha, unda wakala mwingine |

Miundo-mbinu miwili **ipo** . Huduma huchagua mmoja kulingana na modeli utakayochagua:

| Muundo-mbinu | Mtiririko | Uchague lini |
|---|---|---|
| **Mazungumzo ya sauti hadi sauti asilia** (modeli ya wakati halisi) | sauti iingie, modeli, sauti itoke | Unataka mazungumzo ya asili zaidi yenye ucheleweshaji mdogo zaidi. Somo hili linaitumia |
| **Mtiririko mfuatano** | utambuzi wa matamshi, modeli ya maandishi, usanisi wa sauti | Unahitaji modeli ya maandishi, udhibiti kamili wa unukuzi au sauti za Azure, na unakubali ucheleweshaji zaidi |

## 2. Wakala unaosimamiwa au kifungashio kilichopangishwa?

| Chaguo | Mahali mantiki yako inapoendeshwa | Hali | Itumie lini |
|---|---|---|---|
| **Wakala wa sauti unaosimamiwa** (`kind: prompt-voice`, `modelType: managed`) | Foundry. Hakuna msimbo, hakuna kontena, **hakuna upelekwaji wa modeli wako mwenyewe** | GA | Maagizo pamoja na zana yanatosha. **Somo hili** |
| Wakala wa sauti unaosimamiwa pamoja na modeli yako mwenyewe (`modelType: self_deployed`) | Foundry, kwenye upelekwaji uliouunda | GA | Lazima utumie upelekwaji wako mwenyewe (kiasi kinachoruhusiwa, uzingatiaji wa kanuni, modeli ya maandishi ya mtiririko mfuatano) |
| **Kifungashio cha sauti kilichopangishwa** (`conversationEngine: { type: hosted_agent }`) | Wakala wako aliyepangishwa ([Somo la 4](../lesson-4-agentdeployment/README.md)) hutengeneza maandishi ya jibu; kifungashio cha sauti huongeza matamshi | Angalia makala ya Learn: baadhi ya sehemu zake zimewekewa alama ya onyesho la kukagua | Mantiki yako inahitaji msimbo maalum, kama vile mfumo wa kazi au ufikiaji wa data ya faragha |

Chaguo zote mbili zinazosimamiwa hukupa matumizi sawa ya kiteja. Kifungashio kilichopangishwa huongeza huduma mbili ndani ya
`azure.yaml` (lengwa lililopangishwa na kifungashio cha sauti kinachoelekezwa huko kwa kutumia `conversationEngine`). Somo hili
halipeleki kifungashio hicho; anza kwenye
[maelekezo ya Learn](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-voice-agent-cli).

## 3. Mipangilio inayounda mazungumzo

| Mpangilio | Kazi yake | Katika somo hili |
|---|---|---|
| **Modeli** (`model.id`) | Modeli ya sauti ya wakati halisi. Kwa kutumia `modelType: managed`, **huduma** huiendesha | `gpt-realtime-2.1` |
| **Sauti** (`voice`, au `audio.output.voice`) | Jinsi wakala anavyosikika. Sauti za kawaida za Azure kama vile `en-US-AvaNeural` | `en-US-AvaNeural` |
| **Utambuzi wa zamu** (`audio.input.turnDetection`) | Wakati mpigaji simu amemaliza kuzungumza. Huwashwa kwa chaguomsingi. Aina zake ni pamoja na `server_vad` (inayotegemea ukimya), `semantic_vad` na aina za kisemantiki za Azure | Chaguomsingi |
| **Unukuzi** (`audio.input.transcription`) | Maandishi ya alichosema mpigaji simu, kwa ajili ya kumbukumbu na kuonyesha. Jina la modeli *kama* vile `azure-speech`, si upelekwaji | Chaguomsingi |
| **Salamu** (`greeting`) | Anachosema wakala kipindi kinapoanza | Kiolezo |
| **Maagizo** | Maelekezo ya sauti ni mafupi: hulka, mazingira ("kwenye simu"), toni, lengo, vizuizi | Tazama `azure.yaml` |
| **Zana** (`tools`) | Vitendaji ambavyo wakala anaweza kuita. Kiteja chako huendesha `function` zana na kurudisha matokeo | `get_onboarding_checklist` |
| **Umbizo la sauti** | 24 kHz, PCM ya mono ya biti 16 kwa chaguomsingi | Sawa |

Fungua `azure.yaml` katika folda hii. Mipangilio yote iliyo hapo juu unayoweka huwekwa kwenye kizuizi kimoja cha huduma, bila msimbo.
Learn inaorodhesha sehemu zote za kina za mipangilio
[Sanidi wakala wa sauti](https://learn.microsoft.com/azure/foundry/agents/how-to/configure-voice-agent).

> **Chagua modeli huku ratiba ya kusitishwa kwake ikiwa wazi.** Modeli za wakati halisi husitishwa kulingana na
> ratiba iliyochapishwa. Tarehe 10 Desemba 2026 Learn iliorodhesha `gpt-realtime` (2025-08-28) itakayosimamishwa tarehe 2 Machi 2027 (mbadala
> `gpt-realtime-2.1`), `gpt-realtime-mini` tarehe 15 Juni 2027 (mbadala `gpt-realtime-2.1-mini`) na
> `gpt-live-1` tarehe 10 Septemba 2027 (mbadala `gpt-live-1.1`). `azd` Msaada bado unaonyesha
> `gpt-realtime` kuwa chaguomsingi, kwa hivyo somo hili linaweka `gpt-realtime-2.1` waziwazi. Angalia
> [ratiba ya kusitishwa kwa modeli](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
> kabla ya kuunda. Sera ya kozi kuhusu `gpt-5.1` mawakala wa maandishi haitumiki kwa modeli za wakati halisi. Hizo
> ni familia tofauti za modeli zenye tarehe zao.

## 4. Unda na peleka wakala wa sauti

`azd ai agent init --kind prompt-voice` hukutengenezea faili ya maelezo. Hifadhi hii tayari ina
matokeo pamoja na maagizo, salamu na zana za Dev Buddy, kwa hivyo unaweza kuruka `init` na kutumia `azure.yaml` kama ilivyo.
Ili kuona kile `init` kinachotengeneza, kiendeshe kwenye folda tupu ya majaribio:

```powershell
azd ai agent init --kind prompt-voice --agent-name dev-onboarding-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural
```

```bash
azd ai agent init --kind prompt-voice --agent-name dev-onboarding-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural
```

Amri huandika `kind: prompt-voice`, `modelType: managed`, `model.id` na `voice`. `--voice`
Alama **hutumika kwa mawakala wa sauti** wapya `azure.yaml`. Kumbuka kwamba `init` kukiendesha dhidi ya mradi
uliopo pia huandika mwisho wa mradi kwenye `azure.yaml`. Usikabidhi faili hiyo ikiwa ina
mwisho wako halisi ndani yake.

Ili kupeleka wakala wa somo hili, nakili `azure.yaml` kwenye folda tupu, kisha endesha `azd ai agent init`
na uchague mradi wako, au elekeza kwenye mradi ulio nao tayari. Hatua zilizo hapa chini zinadhania kuwa uko ndani ya
folda ambayo `azure.yaml` inafafanua huduma na mazingira ya azd: `dev-onboarding-voice` huduma na mazingira ya azd:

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

`azd provision` inahitajika tu ikiwa mradi bado haupo; ukitumia tena mradi uliopo,
iruke. Kwenye matokeo ya sehemu ya mwisho, tafuta `endpoints.voice` inayoishia kwa `/endpoint/protocols/voice?api-version=v1`.
Hiyo ndiyo anwani ya WebSocket ya itifaki ya sauti.

## 5. Unganisha kutoka Python bila maikrofoni

`voice_client.py` hufungua WebSocket ya Voice Live kuelekea kwa wakala wako kwa kutumia SDK ya Foundry
(`azure-ai-projects` 2.11.0, `project.voice_agents.realtime.connect`) na kuingia kwako mwenyewe
(`DefaultAzureCredential`). Inahitaji tu mwisho wa mradi na jina la wakala:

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

Kiteja huchapisha salamu, hutuma swali lako, hujibu mwito wowote wa zana ndani ya kiteja, na kuchapisha unukuzi,
kiasi cha sauti kilichorudi, muda hadi sauti ya kwanza, na aina za matukio iliyopokea. Ili kitoe sauti ya
swali lililorekodiwa kana kwamba limetoka kwenye maikrofoni, pitisha faili ya WAV ya 24 kHz, biti 16, mono kwa kutumia `--wav question.wav`; kiteja
huitiririsha kwa kasi ya wakati halisi, ikifuatiwa na sekunde moja ya ukimya ili utambuzi wa zamu utambue kuwa umeacha kuzungumza.

### Mtiririko wa matukio

Huhitaji kukariri itifaki, lakini kujua mpangilio husaidia kutatua hitilafu:

| Hatua | Tukio (kutoka seva kwenda kwa kiteja isipobainishwa vinginevyo) | Maana |
|---|---|---|
| 1 | `session.created`, `session.updated` | Kipindi kilifunguliwa kwa mipangilio ya wakala wako |
| 2 | `response.created`, kisha `response.output_audio.delta` na `response.output_audio_transcript.*` | Salamu inachezwa |
| 3 | `conversation.item.create` na `response.create` (kutoka kwa kiteja kwenda kwa seva) | Unatuma zamu iliyoandikwa. Ukiwa na sauti unatuma `input_audio_buffer.append` badala yake |
| 4 | `input_audio_buffer.speech_started` / `speech_stopped` | Utambuzi wa zamu uligundua ulipoanza na ulipoacha kuzungumza (sauti pekee) |
| 5 | `conversation.item.input_audio_transcription.completed` | Maandishi ya ulichosema |
| 6 | `response.function_call_arguments.done` | Wakala anahitaji utumie zana yako. Unajibu kwa `function_call_output` kipengee na `response.create` |
| 7 | `response.output_audio.delta` (nyingi), `response.output_audio_transcript.done` | Jibu linalozungumzwa, katika vipande vidogo unavyocheza vinapowasili |
| 8 | `response.done` | Zamu imeisha. `status` ni `completed`, au hueleza sababu ya kutofanya hivyo |

Kila kitu ni maandishi ya JSON kwenye WebSocket moja; sauti ni base64 ndani ya `delta`. Katika kivinjari ungetumia
matukio yale yale, ndiyo maana SDK huyafichua kama vitu vyenye aina maalum.

## 6. Hiari: tumia maikrofoni

`voice_mic.py` hutiririsha sauti kutoka kwenye maikrofoni yako hadi kwa wakala na kucheza jibu, huku ikiruhusu kuingilia (unapozungumza,
sauti zilizowekwa kwenye foleni hutupwa). Tumia vifaa vya sauti vyenye maikrofoni ili wakala asijisikie mwenyewe.

```powershell
pip install -r requirements-mic.txt
python voice_mic.py
```

```bash
pip install -r requirements-mic.txt
python voice_mic.py
```

> Hatua hii ni **ya hiari na haikuthibitishwa** katika kozi hii: mashine ya majaribio haikuwa na vifaa vya sauti. Ikiwa
> haitendi inavyotarajiwa, jaribu wakala yuleyule katika mazingira ya majaribio ya Foundry portal (**Unda > Mawakala >** wakala wako **> Fungua
> katika mazingira ya majaribio**) ili kutofautisha tatizo la mteja na tatizo la wakala.

## 7. Muda wa kusubiri, gharama, maeneo na usalama

- **Muda wa kusubiri.** Mazungumzo ya kawaida yanahitaji sauti ya kwanza itokee chini ya sekunde moja. Mteja huchapisha
  *muda hadi sauti ya kwanza*. Miito ya zana huongeza muda huo, kwa hiyo hakikisha zana zina kasi, na utumie jibu la muda (fupi la
  "subiri kidogo") kwa zana zinazochukua muda. Usanifu wa hatua kwa hatua huongeza hatua moja ya ziada kwa kila hatua.
- **Gharama.** Gharama huhesabiwa kulingana na tokeni za sauti na huduma za usemi, kwa hiyo kipindi kirefu kisicho na sauti bado
  hugharimu. Funga vipindi ambavyo huhitaji tena. Tukio la `response.done` linaweza kujumuisha makadirio ya gharama ambayo
  mteja huchapisha. Yachukulie kama makadirio, si bili.
- **Maeneo na miundo.** Upatikanaji hutegemea eneo la mradi, muundo, sauti na usajili.
  Angalia ukurasa wa **Miundo** kwenye portal, si somo hili pekee.
- **Usalama.** Usiweke kamwe funguo au tokeni kwenye ukurasa wa wavuti au programu ya simu. Mteja wa Python huingia kwa kutumia
  utambulisho wako wa Microsoft Entra ID. Programu ya kivinjari inapaswa kupata kitambulisho cha muda mfupi kutoka **kwenye seva
  yako ya nyuma**, ambayo hushikilia utambulisho na jukumu la Foundry User. Usiweke kumbukumbu kamili za sauti au nakala za mazungumzo:
  sauti inaweza kumtambulisha mtu, ndiyo maana `.gitignore` huondoa `*.wav`.
- **Vizuizi vya usalama.** Eleza katika maagizo yako kwamba wakala hapaswi kuomba nywila au tokeni, kama maagizo ya somo hili yanavyofanya, na uongeze
  sera ya usalama wa maudhui kama ilivyo katika [Somo la 5](../lesson-5-hosted-agents-production/README.md).

## 8. Safisha

```powershell
azd ai agent delete dev-onboarding-voice --force
```

```bash
azd ai agent delete dev-onboarding-voice --force
```

Ongeza `--force` kwa sababu wakala aliye na vipindi vinavyoendelea au vya hivi karibuni hatafutwa vinginevyo. Futa faili za ndani.
`reply.wav` Ikiwa `azd` ulikuundia mradi maalum, `azd down` huondoa **rasilimali nzima
kundi**: usiendeshe kamwe amri hiyo dhidi ya mradi unaoshiriki na wengine.

## Utatuzi wa matatizo

| Dalili | Sababu | Suluhisho |
|---|---|---|
| `azd ai agent invoke` inasema haiwezi kuanzisha mazungumzo ya sauti | Mawakala wa sauti si mawakala wa maandishi | Tumia `voice_client.py` au mazingira ya majaribio |
| `Setup problem: Set FOUNDRY_PROJECT_ENDPOINT` | Kigezo hicho hakipo | Kiweke kiwe endpoint ya mradi (kwa kutumia `/api/projects/<project>`) |
| `Could not get an access token` | Hujaingia | Endesha `az login` |
| `403` au hitilafu ya ruhusa wakati wa kuunganisha | Jukumu halipo | Omba **Foundry User** kwenye mradi |
| Muundo au sauti imekataliwa wakati wa kusambaza | Haipatikani katika eneo lako | Chagua muundo au sauti nyingine kwenye ukurasa wa **Miundo** wa portal, au eneo jingine |
| `needs 24 kHz, 16-bit, mono PCM` | Muundo wa WAV si sahihi | `ffmpeg -i input.wav -ar 24000 -ac 1 -sample_fmt s16 question.wav` |
| Wakala anamaliza bila sauti | Modality ya kutoa sauti imeondolewa | Acha `outputModalities` kama chaguomsingi au ujumuishe `audio` |
| Hakuna nakala ya ulichosema | Unukuzi umezimwa | Weka `audio.input.transcription.model` kuwa `azure-speech` |
| Wakala anaendelea kujijibu | Vipaza sauti huelekeza sauti kwenye maikrofoni | Vaa vifaa vya sauti vyenye maikrofoni |
| `Timed out waiting for the agent` | Zana au uwezo ni wa polepole | Ongeza `--timeout`, kagua zana |

## Kilichothibitishwa

Kilikaguliwa moja kwa moja, kwa kutumia `azure-ai-projects` 2.11.0 na muundo unaosimamiwa `gpt-realtime-2.1` (hakukuwa na muundo wowote
usambazaji wako mwenyewe uliohitajika):

- **`azd ai agent init`** kwa kutumia `--kind prompt-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural`
  ilitengeneza muundo wa manifest uliotumika hapa (`modelType: managed`, `model.id`, wa kiwango cha juu `voice`). Huweka
  endpoint halisi ya mradi wako katika faili iliyozalishwa ya `azure.yaml`, kwa hiyo usiweke faili hiyo kwenye hifadhi ya msimbo.
- **`azd deploy`** ilikubali manifest na kufikia "Inasambaza wakala wa sauti", lakini kwenye mashine ya majaribio
  ilishindwa mara tatu kwa `AzureDeveloperCLICredential: exit status 1`: ombi la `az` tokeni lilichukua muda mrefu kuliko
  muda mfupi wa kuingia wa azd. Badala yake tuliunda toleo lilelile la wakala kwa kutumia SDK ya Python
  (`agents.create_version` kwa kutumia muundo, maagizo, salamu na zana zilezile). Ukiona hitilafu hii,
  anzisha kwa `az account get-access-token`, kisha ujaribu tena. Kozi hii haikuthibitisha usambazaji safi wa azd.
- **`--text "What should I do on day two?"`**: salamu ilifika kama sauti (baada ya takriban sekunde 9), wakala aliita
  `get_onboarding_checklist` kwa kutumia `{"day": 2}`, akasoma vipengee vitatu kwa sauti, na kutiririsha takriban sekunde 14 za sauti
  pamoja na nakala ya mazungumzo. Muda hadi sauti ya kwanza ulikuwa sekunde 0.78, ukijumuisha mwito wa zana. Takriban matukio 120, hasa
  `response.output_audio_transcript.delta`, `response.output_audio.delta`,
  `response.function_call_arguments.delta` na `response.output_item.added`. Huduma iliripoti takriban
  USD 0.013 kwa zamu hiyo (kama makadirio).
- **`--wav`** kwa faili ya mono ya 24 kHz iliyotiririshwa kwa wakati halisi: wakala alijibu na kuita zana
  (sauti ya kwanza baada ya sekunde 1.5), lakini mteja alichapisha `Heard: (nothing)`, kwa hiyo hakuna nakala ya sauti ya ingizo iliyorudi katika
  jaribio hilo. Usichukulie kuwa nakala ya usemi wako mwenyewe imethibitishwa.
- Usafishaji: wakala alifutwa kwa kutumia force, na orodha iliyoonyeshwa baadaye haikuonyesha waliobaki.

## Vyanzo

- [Mwongozo wa kuanza haraka: Unda wakala wa prompt unaotumia sauti](https://learn.microsoft.com/azure/foundry/agents/quickstarts/prompt-voice-agent)
- [Sanidi wakala wa sauti](https://learn.microsoft.com/azure/foundry/agents/how-to/configure-voice-agent)
- [Mawakala katika Microsoft Foundry (mawakala wa sauti, vipengele vya GA na vya onyesho la kukagua)](https://learn.microsoft.com/azure/foundry/agents/overview)
- [Sambaza wakala wa sauti unaopangishwa](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-voice-agent-cli)
- [Bei za mawakala wanaotumia sauti](https://learn.microsoft.com/azure/foundry/agents/concepts/voice-agent-pricing)
- [Maeneo na vikomo vinavyotumika](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions)
- [Ratiba ya kustaafisha miundo](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)

## Hatua zinazofuata

- Rudi kwa [Somo la 2: unda mawakala](../lesson-2-agent-development/README.md).
- Kisha, [Somo la 12: fuatilia mawakala katika mazingira ya uzalishaji](../lesson-12-production-monitoring/README.md). Chati za sauti
  kama vile muda wa kusubiri wa muunganisho zinahitaji Application Insights.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Kionyozo**:
Hati hii imetafsiriwa kwa kutumia huduma ya tafsiri ya AI [Co-op Translator](https://github.com/Azure/co-op-translator). Ingawa tunajitahidi kupata usahihi, tafadhali fahamu kwamba tafsiri za kiotomatiki zinaweza kuwa na makosa au upungufu wa usahihi. Hati ya asili katika lugha yake halisi inapaswa kuchukuliwa kama chanzo cha mamlaka. Kwa taarifa muhimu, tafsiri ya kitaalamu inayofanywa na binadamu inapendekezwa. Hatutojibu kwa kuelewa vibaya au tafsiri potofu zinazotokea kutokana na matumizi ya tafsiri hii.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->