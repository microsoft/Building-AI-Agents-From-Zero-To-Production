# Somo la 11: Ipe wakala wako sauti kwa kutumia mawakala wa sauti wa Foundry

> **Hali (imethibitishwa dhidi ya Microsoft Learn tarehe 10 Desemba 2026).** Microsoft Foundry **mawakala wa sauti
> zinapatikana kwa jumla (GA)**. Baadhi ya vipengele vinavyohusiana bado viko katika **hakikisho**: mawakala wa sauti wa GPT-Live
> (`sub_protocol: live`), modeli ya `microsoft-realtime-flash-1` vifungo vya SIP, kampeni za simu,
> utoaji baada ya simu, mawakala wasaidizi wa ndani, na WebRTC. Somo hili linatumia tu njia ya GA na kutaja kila kipengele cha
> hakikisho. *Hakikisho* humaanisha hakuna makubaliano ya kiwango cha huduma, vipengele vinaweza kubadilika, na Microsoft
> haipendekezi vitumike katika mazingira ya uzalishaji.

> **Kilichothibitishwa.** Imeendeshwa moja kwa moja tarehe 10 Desemba 2026 dhidi ya mradi wa majaribio wa Foundry:
> `azd ai agent init --kind prompt-voice` (azd 1.40.2, `azure.ai.agents` 1.3.1), kuunda wakala wa sauti unaosimamiwa
> , na `voice_client.py` kwa kutumia `--text` pamoja na `--wav` (salamu, mwito wa zana, manukuu na sauti
> rudi). **Haikuendeshwa:** `azd deploy` hadi kukamilika (tazama sehemu ya mwisho), mteja wa maikrofoni, njia ya kifungashio kinachopangishwa
> na uwanja wa majaribio. Majaribio ya nje ya mtandao huendeshwa katika CI bila akaunti ya Azure.

Katika [Somo la 2](../lesson-2-agent-development/README.md) ulijenga mawakala wa maandishi. Watumiaji wengi halisi hawataki
kuandika: wanataka kuzungumza bila kutumia mikono, na kusikia jibu ndani ya sekunde moja. A **wakala wa sauti**
hufanya hivyo hasa. Katika somo hili utaunda mmoja kwa kutumia `azd` amri moja, utampeleka, na kufanya
mazungumzo naye kutoka Python **bila maikrofoni**.

## Utajifunza nini

- Jinsi wakala wa sauti anavyotofautiana na mawakala wa maandishi uliowajenga awali.
- Njia mbili za kumtumia: **unaosimamiwa** (Foundry hupangisha kila kitu) au **kifungashio kinachopangishwa** (msimbo wako
  ndio unaozalisha majibu).
- Kazi ya mipangilio ya modeli ya muda halisi, sauti, utambuzi wa zamu na unukuzi.
- Jinsi mteja anavyounganisha kupitia WebSocket, na mpangilio wa matukio unayoona katika mazungumzo.
- Jinsi ya kujaribu kwa maandishi yaliyopigwa au faili ya sauti iliyorekodiwa, na (kwa hiari) kwa kutumia maikrofoni.
- Misingi ya muda wa kusubiri, gharama, eneo na usalama.

## Mahitaji ya awali

1. [Somo la 2](../lesson-2-agent-development/README.md) (unajua wakala, maagizo na zana ni nini).
2. Mradi wa Microsoft Foundry katika eneo ambako mawakala wa sauti wanapatikana (tazama
   [maeneo yanayotumika](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#supported-regions)
   na ukurasa wa **Miundo** wa mradi wako).
3. Jukumu la **Mtumiaji wa Foundry** kwenye mradi (linakuwezesha kuunda na kuita mawakala).
4. Umeingia kwenye Azure CLI (`az login`), **Azure Developer CLI (`azd`) 1.37.0 au matoleo mapya zaidi** pamoja na kiendelezi
   `azure.ai.agents` kiendelezi **1.0.0 au matoleo mapya zaidi** (somo liliendeshwa kwa azd 1.40.2 na kiendelezi 1.3.1), na
   **Python 3.12 au matoleo mapya zaidi**.
5. **Dokezo kuhusu gharama.** Mawakala wa sauti hutozwa kwa ingizo na matokeo ya modeli ya muda halisi (tokeni za sauti), utambuzi wa
   hotuba kwa ajili ya manukuu, na vipengele vyovyote vya simu au avatar utakavyoongeza. Mazungumzo mafupi ya majaribio
   hugharimu senti chache; kuacha kipindi kikiwa wazi hakugharimu. Tazama
   [Bei za mawakala wanaotumia sauti](https://learn.microsoft.com/azure/foundry/agents/concepts/voice-agent-pricing).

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

A **wakala wa sauti** ni wakala wa Foundry ambaye mazingira yake ya wakati wa utekelezaji ni kipindi cha moja kwa moja cha **hotuba-kwa-hotuba** badala ya
ombi na jibu. Sauti hutiririka kuelekea pande zote mbili kupitia muunganisho mmoja ulio wazi. Foundry huendesha
kipindi kupitia **Voice Live**, huduma inayoshughulikia utambuzi wa hotuba, **kupokezana zamu** (yaani kujua
wakati ulipoacha kuzungumza), modeli na usanisi wa hotuba.

| | Wakala wa maandishi (Somo la 2) | Wakala wa sauti |
|---|---|---|
| Ingizo na matokeo | Maandishi, ombi moja na jibu moja | Sauti ya mtiririko katika pande zote mbili (maandishi pia yanafanya kazi) |
| Muunganisho | HTTPS (Responses API) | WebSocket moja kwa kila mazungumzo |
| Nani huamua zamu inaisha lini | Wewe (unatuma ujumbe) | Huduma (utambuzi wa zamu) |
| Je, mtumiaji anaweza kukatiza? | Hapana | Ndiyo (kuingilia wakati wa mazungumzo) |
| Jaribu kwa `azd ai agent invoke` | Ndiyo | **Hapana.** Huu si mteja wa sauti. Tumia uwanja wa majaribio au mteja wa Voice Live kama wa somo hili |
| Hali ya mwingiliano | Inaweza kubadilishwa | **Huwekwa wakati wa kuunda na haiwezi kubadilishwa.** Ili kubadilisha, unda wakala mwingine |

Miundo-mbinu miwili **ya usanifu** ipo. Huduma huchagua mmoja kulingana na modeli utakayochagua:

| Usanifu | Mtiririko | Uchague wakati |
|---|---|---|
| **Hotuba asilia-kwa-hotuba** (modeli ya muda halisi) | sauti inaingia, modeli, sauti inatoka | Unataka mazungumzo ya asili zaidi yenye muda mfupi zaidi wa kusubiri. Somo hili linaitumia |
| **Mtiririko wa hatua mfululizo** | utambuzi wa hotuba, modeli ya maandishi, usanisi wa hotuba | Unahitaji modeli ya maandishi, udhibiti kamili wa unukuzi au sauti za Azure, na unakubali muda mrefu zaidi wa kusubiri |

## 2. Wakala unaosimamiwa au kifungashio kinachopangishwa?

| Chaguo | Kinachoendesha mantiki yako | Hali | Kitumie wakati |
|---|---|---|---|
| **Wakala wa sauti unaosimamiwa** (`kind: prompt-voice`, `modelType: managed`) | Foundry. Hakuna msimbo, hakuna kontena, **hakuna upelekaji wa modeli yako mwenyewe** | GA | Maagizo pamoja na zana yanatosha. **Somo hili** |
| Wakala wa sauti unaosimamiwa na modeli yako mwenyewe (`modelType: self_deployed`) | Foundry, kwa kutumia upelekaji uliouunda | GA | Lazima utumie upelekaji wako mwenyewe (kiasi cha matumizi kilichotengwa, uzingatiaji wa kanuni, modeli ya maandishi ya hatua mfululizo) |
| **Kifungashio cha sauti kinachopangishwa** (`conversationEngine: { type: hosted_agent }`) | Wakala wako aliyepangishwa ([Somo la 4](../lesson-4-agentdeployment/README.md)) huzalisha maandishi ya jibu; kifungashio cha sauti huongeza hotuba | Angalia makala ya Learn: baadhi ya sehemu zake zimewekewa alama ya hakikisho | Mantiki yako inahitaji msimbo maalum, kama mfumo wa kazi au ufikiaji wa data ya faragha |

Chaguo zote mbili zinazosimamiwa hukupa matumizi sawa ya mteja. Kifungashio kinachopangishwa huongeza huduma mbili katika
`azure.yaml` (lengwa linalopangishwa na kifungashio cha sauti kinachoelekezwa huko kwa kutumia `conversationEngine`). Somo hili
halipeleki hilo; anza kwenye
[mwongozo wa Learn](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-voice-agent-cli).

## 3. Mipangilio inayounda mazungumzo

| Mpangilio | Kazi yake | Katika somo hili |
|---|---|---|
| **Modeli** (`model.id`) | Modeli ya hotuba ya muda halisi. Kwa kutumia `modelType: managed`, **huduma** huipangisha | `gpt-realtime-2.1` |
| **Sauti** (`voice`, au `audio.output.voice`) | Jinsi wakala anavyosikika. Sauti za kawaida za Azure kama vile `en-US-AvaNeural` | `en-US-AvaNeural` |
| **Utambuzi wa zamu** (`audio.input.turnDetection`) | Wakati mpigaji simu amemaliza kuzungumza. Huwashwa kwa chaguomsingi. Aina zake ni pamoja na `server_vad` (inayotegemea ukimya), `semantic_vad` na aina za kisemantiki za Azure | Chaguomsingi |
| **Unukuzi** (`audio.input.transcription`) | Maandishi ya kile alichosema mpigaji simu, kwa ajili ya kumbukumbu na kuonyesha. Jina la modeli *kama* vile `azure-speech`, si upelekaji | Chaguomsingi |
| **Salamu** (`greeting`) | Kile wakala anachosema kipindi kinapoanza | Kiolezo |
| **Maagizo** | Maelekezo ya sauti ni mafupi: hulka, mazingira ("katika simu"), toni, lengo, mipaka ya usalama | Tazama `azure.yaml` |
| **Zana** (`tools`) | Vitendaji ambavyo wakala anaweza kuita. Mteja wako huendesha `function` zana na kurudisha matokeo | `get_onboarding_checklist` |
| **Muundo wa sauti** | PCM ya mono, biti 16, 24 kHz kwa chaguomsingi | Sawa |

Fungua `azure.yaml` katika folda hii. Mipangilio yote iliyo hapo juu unayoichagua huunda kizuizi kimoja cha huduma, bila msimbo.
Learn hutaja orodha nzima ya sehemu za kina
[Sanidi wakala wa sauti](https://learn.microsoft.com/azure/foundry/agents/how-to/configure-voice-agent).

> **Chagua modeli huku ratiba ya kustaafu ikiwa wazi.** Miundo ya muda halisi hustaafu kulingana na ratiba iliyochapishwa. Tarehe 10 Desemba 2026, Learn iliorodhesha
> ratiba. Mnamo tarehe 10 Desemba 2026 Learn iliorodhesha `gpt-realtime` (2025-08-28) ikistaafu tarehe 2 Machi 2027 (mbadala
> `gpt-realtime-2.1`), `gpt-realtime-mini` tarehe 15 Juni 2027 (mbadala `gpt-realtime-2.1-mini`) na
> `gpt-live-1` tarehe 10 Septemba 2027 (mbadala `gpt-live-1.1`). `azd` ukurasa wa usaidizi bado unaonyesha
> `gpt-realtime` kama chaguomsingi lake, kwa hiyo somo hili linaweka `gpt-realtime-2.1` waziwazi. Angalia
> [ratiba ya kustaafu kwa modeli](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
> kabla ya kuunda. Sera ya kozi ya `gpt-5.1` kwa mawakala wa maandishi haitumiki kwa miundo ya muda halisi. Hii
> ni familia tofauti za modeli zenye tarehe zake za kustaafu.

## 4. Unda na peleka wakala wa sauti

`azd ai agent init --kind prompt-voice` huunda manifesti kwa ajili yako. Hifadhi hii tayari ina
matokeo yenye maagizo, salamu na zana za Dev Buddy, kwa hiyo unaweza kuruka `init` na utumie `azure.yaml` kama ilivyo.
Ili kuona kile ambacho `init` huunda, iendeshe katika folda tupu ya majaribio:

```powershell
azd ai agent init --kind prompt-voice --agent-name dev-onboarding-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural
```

```bash
azd ai agent init --kind prompt-voice --agent-name dev-onboarding-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural
```

Amri huandika `kind: prompt-voice`, `modelType: managed`, `model.id` na `voice`. `--voice`
alama **mpya** Mawakala wa sauti pekee: ili kubadilisha sauti baadaye, hariri `azure.yaml`. Kumbuka kwamba `init` dhidi ya
mradi uliopo pia huandika kituo cha mwisho cha mradi katika `azure.yaml`. Usikabidhi faili hiyo pamoja na kituo chako halisi cha
mwisho ndani yake.

Ili kupeleka wakala wa somo hili, nakili `azure.yaml` kwenye folda tupu, kisha endesha `azd ai agent init`
na uchague mradi wako, au elekeza kwenye mradi ambao tayari unao. Hatua zilizo hapa chini zinadhania uko ndani ya
folda ambayo `azure.yaml` inafafanua `dev-onboarding-voice` huduma na mazingira ya azd:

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
iruke. Katika matokeo ya kituo cha mwisho tafuta `endpoints.voice` inayoishia kwa `/endpoint/protocols/voice?api-version=v1`.
Hiyo ndiyo anwani ya WebSocket ya itifaki ya sauti.

## 5. Unganisha kutoka Python bila maikrofoni

`voice_client.py` hufungua WebSocket ya Voice Live kwa wakala wako kwa kutumia SDK ya Foundry
(`azure-ai-projects` 2.11.0, `project.voice_agents.realtime.connect`) na akaunti yako mwenyewe ya kuingia
(`DefaultAzureCredential`). Inahitaji tu kituo cha mwisho cha mradi na jina la wakala:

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

Mteja huchapisha salamu, huendesha swali lako, hujibu mwito wowote wa zana ndani ya kompyuta yako, na huchapisha manukuu,
kiasi cha sauti kilichorudi, muda hadi sauti ya kwanza, na aina za matukio iliyopokea. Ili iisikie sauti iliyorekodiwa
kama imetoka kwenye maikrofoni, pitisha faili ya WAV ya mono, biti 16, 24 kHz kwa kutumia `--wav question.wav`; mteja
huitiririsha kwa kasi ya wakati halisi, kisha ukimya wa sekunde moja ili utambuzi wa zamu utambue kuwa umeacha kuzungumza.

### Mtiririko wa matukio

Huhitaji kukariri itifaki, lakini kujua mpangilio husaidia kutatua hitilafu:

| Hatua | Tukio (seva kwenda kwa mteja isipobainishwa vinginevyo) | Maana |
|---|---|---|
| 1 | `session.created`, `session.updated` | Kipindi kilifunguliwa kwa mipangilio ya wakala wako |
| 2 | `response.created`, kisha `response.output_audio.delta` na `response.output_audio_transcript.*` | Salamu inachezwa |
| 3 | `conversation.item.create` na `response.create` (mteja kwenda kwa seva) | Unatuma zamu iliyoandikwa. Kwa sauti unatuma `input_audio_buffer.append` badala yake |
| 4 | `input_audio_buffer.speech_started` / `speech_stopped` | Utambuzi wa zamu ulibaini ulipoanza na ulipoacha kuzungumza (sauti pekee) |
| 5 | `conversation.item.input_audio_transcription.completed` | Maandishi ya kile ulichosema |
| 6 | `response.function_call_arguments.done` | Wakala anataka kutumia zana yako. Unajibu kwa `function_call_output` kipengee na `response.create` |
| 7 | `response.output_audio.delta` (nyingi), `response.output_audio_transcript.done` | Jibu linalozungumzwa, katika vipande vidogo unavyocheza vinapowasili |
| 8 | `response.done` | Zamu imeisha. `status` ni `completed`, au inaeleza sababu ya kutofanya hivyo |

Kila kitu ni maandishi ya JSON kwenye WebSocket moja; sauti iko ndani ikiwa base64 `delta`. Katika kivinjari ungetumia
matukio yale yale, ndiyo maana SDK huyawasilisha kama vitu vyenye aina maalum.

## 6. Hiari: tumia maikrofoni

`voice_mic.py` hutiririsha sauti kutoka kwenye maikrofoni yako kwenda kwa wakala na kucheza jibu, huku ikiruhusu kuingilia (unapozungumza,
sauti iliyowekwa kwenye foleni hutupwa). Tumia vifaa vya sauti vya kichwani ili wakala asijisikie mwenyewe.

```powershell
pip install -r requirements-mic.txt
python voice_mic.py
```

```bash
pip install -r requirements-mic.txt
python voice_mic.py
```

> Hatua hii ni **ya hiari na haikuthibitishwa** katika kozi hii: mashine ya majaribio haikuwa na vifaa vya sauti. Ikiwa
> haitendi vizuri, jaribu wakala huyo huyo katika uwanja wa majaribio wa Foundry portal (**Unda > Mawakala >** wakala wako **> Fungua
> katika uwanja wa majaribio**) ili kutofautisha tatizo la mteja na tatizo la wakala.

## 7. Muda wa kusubiri, gharama, maeneo na usalama

- **Muda wa kusubiri.** Mazungumzo ya kawaida yanahitaji sauti ya kwanza ipatikane chini ya sekunde moja. Mteja huchapisha
  *muda hadi sauti ya kwanza*. Miito ya zana huongeza muda huo, kwa hiyo hakikisha zana ni za haraka, na utumie jibu la muda (fupi kama
  "subiri kidogo") kwa zana zinazochelewa. Usanifu wa hatua kwa hatua huongeza safari moja kwa kila hatua.
- **Gharama.** Malipo hutegemea tokeni za sauti na huduma za matamshi, kwa hiyo kipindi kirefu kisicho na sauti bado
  hugharimu. Funga vipindi ambavyo huvihitaji tena. Tukio la `response.done` linaweza kujumuisha gharama inayokadiriwa ambayo
  mteja huchapisha. Ichukulie kama makadirio, si bili.
- **Maeneo na miundo.** Upatikanaji hutegemea eneo la mradi, modeli, sauti na usajili.
  Angalia ukurasa wa **Modeli** kwenye portal, si somo hili pekee.
- **Usalama.** Usiweke kamwe funguo au tokeni kwenye ukurasa wa wavuti au programu ya simu. Mteja wa Python huingia kwa kutumia
  utambulisho wako wa Microsoft Entra ID. Programu ya kivinjari inapaswa kupata kitambulisho cha muda mfupi kutoka **seva yako ya
  nyuma**, ambayo huhifadhi utambulisho na jukumu la Foundry User. Usiweke kumbukumbu za sauti nzima au nakala za mazungumzo:
  sauti inaweza kumtambua mtu, ndiyo maana `.gitignore` haijumuishi `*.wav`.
- **Vizuizi vya usalama.** Eleza katika maagizo yako kwamba wakala hapaswi kuomba nywila au tokeni, kama maagizo ya somo hili yanavyofanya, na uongeze sera ya usalama wa maudhui kama ilivyo katika
  Somo la 5 [Somo la 5](../lesson-5-hosted-agents-production/README.md).

## 8. Safisha

```powershell
azd ai agent delete dev-onboarding-voice --force
```

```bash
azd ai agent delete dev-onboarding-voice --force
```

Ongeza `--force` kwa sababu vinginevyo wakala aliye na vipindi vinavyoendelea au vya hivi karibuni hatafutwa. Futa faili za ndani
`reply.wav` faili. Ikiwa `azd` ulitengeneza mradi maalum kwa ajili yako, `azd down` huondoa **rasilimali nzima
kikundi**: usiwahi kuiendesha kwenye mradi unaoshiriki na wengine.

## Utatuzi wa matatizo

| Dalili | Sababu | Suluhisho |
|---|---|---|
| `azd ai agent invoke` inasema haiwezi kuanzisha mazungumzo ya sauti | Mawakala wa sauti si mawakala wa maandishi | Tumia `voice_client.py` au uwanja wa majaribio |
| `Setup problem: Set FOUNDRY_PROJECT_ENDPOINT` | Kigezo hakipo | Kiweke kiwe endpoint ya mradi (kwa kutumia `/api/projects/<project>`) |
| `Could not get an access token` | Hujaingia | Endesha `az login` |
| `403` au hitilafu ya ruhusa wakati wa kuunganisha | Jukumu halipo | Omba **Foundry User** kwenye mradi |
| Modeli au sauti imekataliwa wakati wa kupeleka | Haipatikani katika eneo lako | Chagua modeli au sauti nyingine kwenye ukurasa wa **Modeli** wa portal, au eneo jingine |
| `needs 24 kHz, 16-bit, mono PCM` | Umbizo la WAV si sahihi | `ffmpeg -i input.wav -ar 24000 -ac 1 -sample_fmt s16 question.wav` |
| Wakala anamaliza bila sauti | Aina ya matokeo ya sauti imeondolewa | Iache `outputModalities` ikiwa chaguo-msingi au ijumuishwe `audio` |
| Hakuna nakala ya ulichosema | Unukuzi umezimwa | Weka `audio.input.transcription.model` kuwa `azure-speech` |
| Wakala anaendelea kujijibu mwenyewe | Spika zinarudisha sauti kwenye maikrofoni | Vaa vifaa vya sauti vya kichwani |
| `Timed out waiting for the agent` | Zana au uwezo ni wa polepole | Ongeza `--timeout`, kagua zana |

## Yaliyothibitishwa

Ilijaribiwa moja kwa moja, kwa kutumia `azure-ai-projects` 2.11.0 na modeli inayosimamiwa `gpt-realtime-2.1` (hakuna modeli
ambayo ulihitaji kuipeleka mwenyewe):

- **`azd ai agent init`** kwa kutumia `--kind prompt-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural`
  ilitoa muundo wa manifest uliotumika hapa (`modelType: managed`, `model.id`, ya kiwango cha juu `voice`). Inaandika
  endpoint halisi ya mradi wako kwenye `azure.yaml`, kwa hiyo usiweke faili hiyo kwenye mfumo wa udhibiti wa matoleo.
- **`azd deploy`** ilikubali manifest na kufikia "Deploying voice agent", lakini kwenye mashine ya majaribio
  ilishindwa mara tatu kwa `AzureDeveloperCLICredential: exit status 1`: ombi la `az` tokeni lilizidi muda mfupi wa kusubiri wa kuingia wa azd kwa sababu lilikuwa polepole
  . Badala yake tuliunda toleo lile lile la wakala kwa kutumia Python SDK
  (`agents.create_version` kwa modeli, maagizo, salamu na zana ile ile). Ukiona hitilafu hii,
  anzisha kwa `az account get-access-token`, kisha ujaribu tena. Kozi hii haikuthibitisha upelekaaji safi wa azd.
- **`--text "What should I do on day two?"`**: salamu ilifika kama sauti (baada ya takriban sekunde 9), wakala aliita
  `get_onboarding_checklist` kwa kutumia `{"day": 2}`, akasoma vipengee vitatu, na kutiririsha takriban sekunde 14 za sauti
  pamoja na nakala ya mazungumzo. Muda hadi sauti ya kwanza ulikuwa sekunde 0.78, ikijumuisha mwito wa zana. Takriban matukio 120, mengi yakiwa
  `response.output_audio_transcript.delta`, `response.output_audio.delta`,
  `response.function_call_arguments.delta` na `response.output_item.added`. Huduma iliripoti takriban
  USD 0.013 kwa zamu hiyo (makadirio).
- **`--wav`** kwa faili ya mono ya 24 kHz iliyotiririshwa kwa wakati halisi: wakala alijibu na kuiita zana
  (sauti ya kwanza ilifika baada ya sekunde 1.5), lakini mteja alichapisha `Heard: (nothing)`, kwa hiyo hakuna nakala ya ingizo iliyorejeshwa katika
  jaribio hilo. Ichukulie nakala ya usemi wako mwenyewe kuwa haijathibitishwa.
- Usafishaji: wakala alifutwa kwa kutumia force, na orodha iliyotolewa baadaye ilionyesha kuwa hakuna aliyebaki.

## Vyanzo

- [Mwongozo wa kuanza haraka: Unda wakala wa maelekezo unaotumia sauti](https://learn.microsoft.com/azure/foundry/agents/quickstarts/prompt-voice-agent)
- [Sanidi wakala wa sauti](https://learn.microsoft.com/azure/foundry/agents/how-to/configure-voice-agent)
- [Mawakala katika Microsoft Foundry (mawakala wa sauti, vipengele vilivyotolewa kwa ujumla na vya hakikisho)](https://learn.microsoft.com/azure/foundry/agents/overview)
- [Peleka wakala wa sauti unaopangishwa](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-voice-agent-cli)
- [Bei za mawakala wanaotumia sauti](https://learn.microsoft.com/azure/foundry/agents/concepts/voice-agent-pricing)
- [Maeneo na vikomo vinavyotumika](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions)
- [Ratiba ya kusitishwa kwa modeli](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)

## Hatua zinazofuata

- Rudi kwenye [Somo la 2: unda mawakala](../lesson-2-agent-development/README.md).
- Ifuatayo, [Somo la 12: fuatilia mawakala katika mazingira ya uzalishaji](../lesson-12-production-monitoring/README.md). Chati za sauti
  kama zile za muda wa kusubiri wa muunganisho zinahitaji Application Insights.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Kionyozo**:
Hati hii imetafsiriwa kwa kutumia huduma ya tafsiri ya AI [Co-op Translator](https://github.com/Azure/co-op-translator). Ingawa tunajitahidi kupata usahihi, tafadhali fahamu kwamba tafsiri za kiotomatiki zinaweza kuwa na makosa au upungufu wa usahihi. Hati ya asili katika lugha yake halisi inapaswa kuchukuliwa kama chanzo cha mamlaka. Kwa taarifa muhimu, tafsiri ya kitaalamu inayofanywa na binadamu inapendekezwa. Hatutojibu kwa kuelewa vibaya au tafsiri potofu zinazotokea kutokana na matumizi ya tafsiri hii.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->