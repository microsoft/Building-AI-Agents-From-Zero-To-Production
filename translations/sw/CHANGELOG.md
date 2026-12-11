# Kumbukumbu ya mabadiliko

Mabadiliko yote muhimu ya **Kujenga Mawakala wa AI kuanzia Sifuri hadi Uzalishaji** yameandikwa hapa.

Muundo huu unatokana na [Weka Kumbukumbu ya Mabadiliko](https://keepachangelog.com/en/1.1.0/).
Kozi hii ni mtaala unaoendelea kubadilika badala ya kifurushi cha programu chenye matoleo, kwa hiyo maingizo yamepangwa
kulingana na tarehe ambayo seti ya mabadiliko ilikamilika badala ya nambari ya toleo la kisemantiki.

## 10 Desemba 2026

- Imeongezwa [Somo la 8: Mawakala Wenyeji kwenye Kundi Lako la AKS](./lesson-8-hosted-agents-on-aks/README.md)
  kwa **hakikisho** chaguo la kutumia AKS yako mwenyewe. Linaeleza wakati wa kulichagua, muundo wa uendeshaji na utambulisho unaoshirikiwa, vikwazo vya
  toleo la hakikisho (ikiwemo kutoweza kusambaza msimbo wa chanzo, kwa hiyo
  picha ya kontena inahitajika), mitandao na ruhusa, pamoja na maelekezo ya kusambaza, kuitisha na kufuatilia
  hatua kwa hatua. Linajumuisha wakala wa mfano unaotumia kontena na `azure.yaml` unaotumia
  `agentHosting`, na `aks_preflight.py` zana ya nje ya mtandao inayokagua kundi la AKS kulingana na
  mahitaji yaliyoandikwa. Ujuzi mpya wa `aks-hosted-agents` na majaribio ya nje ya mtandao yamejumuishwa. Wakala wa
  mfano na picha yake ya kontena vilijaribiwa kwenye `gpt-5.1` usambazaji nje ya AKS.
  Utoaji wa rasilimali za kundi, usambazaji kwenye AKS na ufuatiliaji vinafuata Microsoft Learn na
  mfano rasmi na havijajaribiwa mwanzo hadi mwisho, kwa sababu vinahitaji usajili uliowezeshwa kwa hakikisho na
  nodi za Kata zinazotozwa.
- Imeongezwa [maabara ya wakala wa maelekezo yaliyohifadhiwa na mfumo wa majaribio wa Microsoft Copilot](./lesson-2-agent-development/saved-agents/README.md).
  Wanafunzi wanaweza kulinganisha ufafanuzi wa maelekezo wenye matoleo, mfumo wa majaribio wa hakikisho wenye
  eneo la faili kwa kila mazungumzo, na mazingira yaliyopo ya Python yanayopangishwa. Mfano wa mfumo wa majaribio huwezesha kusoma faili/na kuandika
  bila kuwezesha amri za shell, upakuaji wa wavuti au mawakala wadogo.
- Mifano inayoweza kuendeshwa imesasishwa ili itumie vipengele vya SDK vinavyooana na vilivyofungwa kwenye matoleo mahususi. Usajili wa DevUI,
  uorodheshaji wa hifadhi ya vekta, ingizo za tathmini, usambazaji wa huduma pangishi, uchezaji upya wa mazungumzo ya ChatKit, ugunduzi wa Toolbox ulioidhinishwa na
  ushughulikiaji wa majibu ya maombi ya A2A vimesahihishwa./ya majibu ya maombi.
- Imepanuliwa [CI ya kozi](./README.md#validate-the-samples) kutoka kwa ukaguzi wa byte-compilation na viungo vya hati zilizobadilishwa
  hadi majaribio ya mikataba ya utekelezaji, ukaguzi wa kiolesura, miundo ya kontena inayoanzisha mawakala wa Lesson 4 hosted
  na Lesson 8 AKS, ukaguzi wa ufafanuzi wa azd, na faili zote za Markdown zinazodumishwa.
  Maombi ya kuvuta na uendeshaji wa kila wiki hayahitaji vitambulisho vya Azure. Jaribio tofauti la mikono linaweza
  kulenga usambazaji uliopo wa hosted, prompt chaguomsingi au harness inayosimamiwa. Mitiririko ya kazi ya GitHub Actions
  inakaguliwa kwa actionlint, ikijumuisha violezo vya usambazaji na tathmini vya Lesson 13.
  Uendeshaji wa kwanza kwenye GitHub ulipata kasoro mbili ambazo hazikujitokeza katika uendeshaji wa ndani: lychee 0.24 ilipakia upya
  kumbukumbu yake, kwa hiyo kikagua viungo kilihamishiwa kwenye `lychee-action` 2.9.0, na ukaguzi wa kontena
  sasa hujaribu tena kwa hitilafu yoyote ya muunganisho, kwa sababu Docker kwenye Linux huweka upya muunganisho wa port iliyochapishwa
  hadi seva iliyo ndani ya kontena ianze kusikiliza.
- Dependabot imepanuliwa zaidi ya GitHub Actions hadi kwenye seti saba za mahitaji ya Python zilizofungwa kwenye matoleo mahususi, sehemu ya mbele ya ChatKit
  na picha za msingi za kontena. Masasisho huwekwa pamoja katika maombi ya kuvuta ya kila wiki, baada ya
  kipindi cha kusubiri cha siku saba, ili mtiririko wa uthibitishaji wa kozi uyajaribu kabla ya kuyaunganisha.
- Mnyororo wa zana uliothibitishwa umehamishiwa kwenye **azd 1.40.2** na kiendelezi cha **Foundry agents 1.3.1**
  (kilichotumika awali `1.0.0-beta.22`). Maombi ya kuvuta hujaribu matoleo hayo yaliyofungwa. Uendeshaji wa kila wiki pia hujaribu
  azd mpya zaidi na `azd ext install microsoft.foundry`, ambayo ndiyo njia ya usakinishaji inayofundishwa na masomo
  , ili toleo jipya la juu lionekane hapo kabla halijawafikia wanafunzi. Kifurushi
  `microsoft.foundry` hakijumuishi kiendelezi cha Beta evaluations
  (`azure.ai.evaluations`, kinachotumiwa na `azd ai eval`) au kiendelezi cha Beta dataset
  (`azure.ai.dataset`, kinachotumiwa na `azd ai dataset`); masomo yanavyovihitaji huvisakinisha moja kwa moja.
  Uendeshaji wa usakinishaji safi ulionyesha kuwa amri za dataset katika usafishaji wa Lesson 9 hazikufaulu ukaguzi wa
  hati hadi kiendelezi hicho kifungwe kwenye toleo maalum.
- Imeongezwa majaribio ya mikataba ya hazina nje ya mtandao (`tests/test_repository_contracts.py`). Kuendesha ukaguzi wa CI
  dhidi ya manifesti iliyoharibiwa kimakusudi kulionyesha kuwa `azd ai agent doctor --local-only` haithibitishi
  kuwa sehemu ya kuanzia ya usambazaji wa msimbo ipo, kwa hiyo majaribio hukagua folda ya mradi, sehemu ya kuanzia, Dockerfile na vigeu vilivyoandikwa vya kila ufafanuzi wa azd.
  Pia hushindwa ikiwa seti ya majaribio haijaunganishwa kwenye CI na huchanganua chanzo kutafuta miundo iliyostaafishwa, wateja wa zamani na vitambulisho au siri halisi.
  Kila kanuni ilithibitishwa kushindwa ilipopata ukiukaji uliowekwa kimakusudi, bila kuchapisha thamani iliyolingana.
  Kila kanuni ilithibitishwa kushindwa ilipopata ukiukaji uliowekwa kimakusudi, bila kuchapisha thamani iliyolingana.
- Imeongezwa ukaguzi wa nyaraka, `.github/scripts/check_azd_docs.py`, ambao hutambua `azd` amri katika
  mifano ya Markdown na vizuizi vya GitHub Actions `run:` ikilinganishwa na `--help`ya CLI iliyosakinishwa, na hushindwa
  amri ndogo au alama isiyojulikana. Hufanya kazi kwenye CI kwa matoleo ya kiendelezi yaliyofungwa katika
  `.github/azd-extensions.txt`, na kila wiki kwa toleo jipya zaidi, ili alama iliyopewa jina jipya igunduliwe
  kabla mwanafunzi hajaitumia. Uendeshaji wa mwisho wa ndani, katika usanidi safi wa azd wenye viendelezi
  vilivyofungwa pekee, ulikagua amri 337 (tofauti 64) bila amri zilizopitwa na wakati. Jaribio la awali la
  hati yenye makosa sita yaliyowekwa kimakusudi liliripoti yote sita.
- Mzunguko wa maisha wa modeli umeandikwa na kinga ya kila wiki imeongezwa. Microsoft Learn inaorodhesha `gpt-5-codex` kustaafu kwa
  tarehe 17 Machi 2027 na `gpt-5.1` tarehe 13 Julai 2027, kwa hiyo README kuu na `AGENTS.md` sasa zinasema hivyo na
  zinaeleza jinsi ya kuhamia kwenye modeli mpya zaidi. `.github/scripts/check_model_lifecycle.py` husoma ratiba ya Learn ya
  kustaafu, hutafuta kila modeli iliyotajwa kwenye chanzo, na hutoa onyo siku 180 kabla ya kustaafu na
  hushindwa siku 60 kabla. Huendeshwa kwa ratiba ya kila wiki badala ya kwenye maombi ya kuvuta. Modeli za kozi
  zenyewe hazijabadilishwa na bado zinahitaji uamuzi kabla ya tarehe hizo.
- Masomo ya 1–7 yaliendeshwa dhidi ya mradi halisi wa Microsoft Foundry (`gpt-5.1`) na yaliyobainika yakasahihishwa.
  Mteja wa Lesson 7 sasa husoma A2A Agent Card kabla ya kuita seva, na seva hairudii tena
  jibu la mwisho. Jaribio la kwanza la moja kwa moja la wakala mwenyeji wa Lesson 4 lilijibu ombi lisilohusiana na mada, kwa hiyo maagizo yake ya upeo yameimarishwa na seti kamili ya majaribio
  ya moja kwa moja sasa inapita. Mfano mmoja wa Lesson 2 unaohitaji tokeni binafsi ya GitHub haukuendeshwa, na hatua za Lesson 5 za kutumia hifadhi yako mwenyewe na
  mwenyeji wa uwezo hazikujaribiwa moja kwa moja.
  mwenyeji wa uwezo hazikujaribiwa moja kwa moja.
- Imeongezwa [Lesson 9: Kiboreshaji cha Wakala](./lesson-9-agent-optimizer/README.md) (hakikisho), chenye mzunguko wa
  uboreshaji unaoendeshwa na tathmini na ukaguzi wa wagombea. Mshindi aliyejaribiwa moja kwa moja aliboresha
  alama iliyopimwa lakini akaendana mno na seti ndogo ya data, kwa hiyo somo linahitaji tathmini ya data iliyotengwa kabla ya matumizi.
- Imeongezwa [Lesson 10: Ratiba](./lesson-10-routines/README.md) (hakikisho), zenye uendeshaji wa wakala uliopangwa na
  unaotokana na matukio, historia ya uendeshaji, usimamizi wa mzunguko wa maisha na usafishaji. Ratiba za mara moja na za cron za kila dakika tano
  zilijaribiwa moja kwa moja; njia zinazoanzishwa na matukio zimeandikwa lakini hazijathibitishwa.
- Imeongezwa [Lesson 11: Mawakala wa Sauti](./lesson-11-voice-agents/README.md), inayohusu njia ya sauti inayosimamiwa ya GA
  na mipaka ya hakikisho kuhusu realtime, simu na vipengele vinavyohusiana. Wateja wa maandishi yaliyochapwa na WAV
  walijaribiwa moja kwa moja; mazingira safi ya `azd deploy` na ingizo la maikrofoni bado havijathibitishwa.
- Imeongezwa [Lesson 12: Ufuatiliaji wa Uzalishaji](./lesson-12-production-monitoring/README.md), inayohusu
  ufuatiliaji wa Application Insights, KQL na tathmini endelevu. Hoja za mwisho zilizochujwa, za ujazo na
  za hitilafu ziliendeshwa tena moja kwa moja na huhesabu mara moja tu vipindi vya wakala vilivyo upande wa seva.
- Imeongezwa [Lesson 13: CI/CD kwa Mawakala](./lesson-13-agent-cicd/README.md), yenye violezo vya GitHub Actions
  kwa ukaguzi wa maombi ya kuvuta nje ya mtandao, majaribio ya staging, vizingiti vya tathmini, uhamishaji wa toleo na urejeshaji.
  Amri ziliendeshwa tena dhidi ya mradi wa muda; wala uendeshaji uliopangishwa na GitHub wala
  `azd pipeline config` havikuendeshwa.
- Imeongezwa [Lesson 14: Kumbukumbu na Ujuzi](./lesson-14-memory-and-skills/README.md) (hakikisho), inayohusu
  kumbukumbu za mazungumzo mbalimbali, utenganishaji wa watumiaji, ufutaji wa kumbukumbu na ujuzi unaoweza kutumika tena wenye matoleo. Mitiririko ya kazi ya
  SDK ilijaribiwa moja kwa moja; `azd ai skill` utendaji wa CLI bado haujathibitishwa.

## 2 Desemba 2026

### Imeongezwa
- **Kuchagua aina ya wakala** katika Lesson 1: Foundry prompt, prompt ya sauti na mawakala wenyeji;
  miito ya moja kwa moja ya Responses API; mawakala wa Microsoft 365 Copilot wa aina za declarative na custom engine; na
  Microsoft Copilot harness kama chaguo la mazingira ya utekelezaji, si aina nyingine ya wakala.
- Miunganiko mifupi katika Masomo ya 4–7 inaeleza kwa nini Developer Onboarding Agent hutumia wakala mwenyeji,
  jinsi toolbox zinavyofanya kazi katika aina mbalimbali za mawakala, na jinsi mawakala wadogo waliojengewa ndani wanavyotofautiana na wenzao wa A2A kwenye mtandao.
- Ulinganisho wa uzalishaji, kipengee cha orodha ya ukaguzi wa usimamizi wa mazingira ya utekelezaji na zoezi la kuainisha hali
  katika Lesson 5, pamoja na viungo vya vyanzo vya sasa katika kila somo.

### Imebadilishwa
- Usasishaji umethibitishwa dhidi ya nyaraka za Microsoft za **2 Desemba 2026**. Microsoft
  Copilot harness katika Foundry bado iko katika **(hakikisho)**, na uchaguzi wakati wa kuunda pekee, bila
  usaidizi wa kutumia modeli yako mwenyewe na bila pendekezo la matumizi ya uzalishaji.
- Uboreshaji wa Copilot Studio umetofautishwa na **(hakikisho)**, linalounda wakala mpya wa harness kutoka kwa wakala wa
  kawaida, na chaguo la mazingira ya utekelezaji la Foundry linalopatikana wakati wa kuunda pekee.
- Mwongozo wa zamani umesahihishwa: **Azure AI User → Foundry User**, bila malipo/ufuatiliaji unaoendelea kila wakati →
  telemetria iliyosanidiwa wazi yenye uwezekano wa gharama, uhamishaji unaoendelea → sampuli ambayo tayari
  imehamishwa, na madai kuhusu Code Interpreter → sampuli ya usimbaji iliyosafirishwa inayotumia modeli pekee.
- Mitandao binafsi imetenganishwa na chaguo la msingi la/hifadhi ya kawaida: BYO virtual networking
  inaunga mkono vyote viwili. Tofauti kati ya Hosted Agent na Capability Host imehifadhiwa.
- Vipande vya awali vya Toolbox SDK vimetiwa alama kuwa vya kihistoria au vya kielelezo na vimeunganishwa na mwongozo wa sasa wa usimamizi
  bila kubadilisha sampuli za msimbo au utegemezi uliofungwa. Mwongozo wa uhamishaji umefafanuliwa kuwa
  unarekodi saini za SDK za Julai badala ya matoleo ya sasa ya utegemezi.
- Nafasi ya muda ya chaguo za upangishaji za baadaye kwenye README kuu imebadilishwa na muhtasari wa aina za mawakala, na
  mwongozo wa kustaafu kwa GitHub Models umebadilishwa kuwa wakati uliopita.
- Viungo vya rasilimali za ChatKit na A2A zilizohamishwa vimerekebishwa, nyaraka za Learn MCP zimeunganishwa badala ya sehemu yake
  ya mwisho ya kimfumo, na kipengee cha mpango wa utekelezaji ambacho hakipo kimeondolewa kwenye Lesson 4.

### Imepitwa na wakati / Imeondolewa
- **Mitiririko ya kazi ya Foundry ya aina ya declarative (hakikisho) ilistaafishwa tarehe 1 Desemba 2026.** Tumia
  uratibu unaotegemea msimbo pamoja na Microsoft Agent Framework katika wakala mwenyeji. Hili halistaafishi mitiririko ya kazi ya Agent
  Framework. Tazama [mwongozo wa uhamishaji wa huduma](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/workflow#migration-guide).
  `MIGRATION-GUIDE.md` ni rejeleo la SDK la Julai 2026, si mwongozo wa mabadiliko ya huduma.

## 13 Julai 2026

### Imeongezwa
- **Usafi wa hazina kwa ajili ya kushiriki hadharani** — imeimarishwa `.gitignore` kwa sehemu maalum za
  Python / notebook / siri / mfumo wa uendeshaji (aina mbadala za faili za env, `.pytest_cache/`, `.mypy_cache/`,
  `.ruff_cache/`, `.ipynb_checkpoints/`, `*.egg-info/`), huku faili zote zikiendelea `*.env.example`
  kufuatiliwa. Hii `CHANGELOG.md`imeongezwa, pamoja na mwongozo wa `AGENTS.md` wachangiaji/wa wakala na ujuzi wa kozi
  faili.

### Imebadilishwa
- Hazina imeandaliwa kushirikiwa hadharani: vitambulisho binafsi na vya mazingira halisi vimeondolewa
  (majina ya akaunti, mradi, kikundi cha rasilimali na utambulisho) kwenye nyaraka zilizochapishwa, na ripoti ya ndani ya uchambuzi wa pengo la
  kisasa/imeondolewa kwenye hazina (muhtasari wake unaolenga wanafunzi umo katika
  kumbukumbu hii ya mabadiliko).

## [2026 Foundry modernisation]

Usasishaji kamili wa kiufundi, istilahi na mtaala unaoleta kozi kulingana na mfumo wa
**Microsoft Foundry 2026** . Tazama `MIGRATION-GUIDE.md` kwa maelezo ya uhamishaji wa kiwango cha msimbo.

### Imeongezwa
- **Lesson 5 – Mawakala Wenyeji wa Uzalishaji** (`lesson-5-hosted-agents-production/`): Hosted Agents dhidi ya
  Capability Hosts, Cosmos DB yako mwenyewe / Storage / AI Search, kumbukumbu na uhifadhi wa nyuzi za mazungumzo,
  mitiririko ya idhini ya Hosted MCP, na orodha ya ukaguzi wa usimamizi.
- **Lesson 6 – Microsoft Toolbox** (`lesson-6-toolbox/`): fafanua zana mara moja na uzisimamie
  katikati, pamoja na sampuli inayoweza kuendeshwa ya kuzitumia (`toolbox_agent.py`) inayofikia toolbox kupitia
  sehemu moja ya mwisho ya MCP.
- **Lesson 7 – Mawakala Wengi na A2A** (`lesson-7-multi-agent-a2a/`): fichua wakala kupitia itifaki huria ya
  Agent-to-Agent (A2A) itifaki (`a2a_server.py`) na utumie wakala wa mbali kama rika
  (`a2a_client.py`). Imethibitishwa moja kwa moja kuanzia mwanzo hadi mwisho.
- **Wakala wa Mapendekezo ya Kazi** (`lesson-2-agent-development/task-recommendation-agent.py`):
  unatekeleza Hali ya 2 ya Lesson 1 ukitumia seva ya mbali ya GitHub MCP kama zana.
- **Hati ya usanidi wa hifadhi ya vekta** (`setup_vector_store.py`): huunda na kujaza hifadhi ya vekta
  ambayo wakala wa kutafuta wafanyakazi hutegemea (iliyorejelewa awali lakini haikuwepo.).
- **Jaribio fupi la CI + ukaguzi tuli** (`.github/workflows/smoke-test-hosted-agent.yml`): kazi `static` huendeshwa
  `py_compile` na markdown-link-check kwenye kila PR/push; kazi `smoke` huendesha AI Smoke Test
  kitendo kwa wakala mwenyeji aliyepelekwa (OIDC, `workflow_dispatch`).
- **Masharti ya awali na mwongozo wa usanidi** vimeongezwa kwa kila somo na README ya msingi
  (Python 3.12+, `az login`mwongozo wa modeli, gharama na usafishaji).
- **Hati mpya kuu**: `MIGRATION-GUIDE.md`.

### Mabadiliko
- **Kubadilisha chapa**: *Azure AI Foundry* → **Microsoft Foundry** katika kozi nzima.
- **Uhamishaji wa SDK** kwenda kwenye kiolesura cha sasa cha Microsoft Agent Framework — sampuli sasa zinatumia
  `agent-framework` `1.2.0` pamoja na `FoundryChatClient` na **Responses API**, kuchukua nafasi ya
  ya awali `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` miundo.
- **Vitegemezi vilivyowekwa matoleo maalum**: `requirements.txt` sasa huweka `agent-framework`, `agent-framework-foundry`
  na vifurushi vinavyohusiana badala ya kusakinisha matoleo ya awali yasiyobandikwa, ili kufanya sampuli ziweze kutolewa tena kwa matokeo yaleyale.
- **Vigeu vya mazingira** vimesawazishwa katika `deploy.py`, `agent.yaml`, `main.py` na
  `.env.example` faili.
- Michoro ya usanifu wa README na wakala/katalogi ya matukio imeandikwa upya ili ilingane na msimbo uliotolewa.

### Imerekebishwa
- Kiungo kilichovunjika kwenye README ya msingi kuelekea Somo la 4 kimerekebishwa (`lesson-4-agentdeployment`).
- README ya Somo la 3 iliyokuwa tupu awali imeandikwa (tathmini + uangalizi).
- Imebadilisha muundo uliopitwa na wakati wa `asyncio.get_event_loop().run_until_complete` katika wakala wa
  mapendekezo ya kujifunza.

### Vilivyopitwa na wakati / Vimeondolewa
- Matumizi yote ya **GPT-4o / GPT-4.1** yaliyoondolewa. Sampuli za mazungumzo na tathmini sasa zinatumia
  **gpt-5.1**; sampuli za uandishi wa msimbo zinatumia **gpt-5-codex**.
- Imeelezwa kuwa **GitHub Models** inaondolewa (Julai 30, 2026); kozi inatumia modeli zote
  kupitia Microsoft Foundry na haitegemei GitHub Models.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Kionyozo**:
Hati hii imetafsiriwa kwa kutumia huduma ya tafsiri ya AI [Co-op Translator](https://github.com/Azure/co-op-translator). Ingawa tunajitahidi kupata usahihi, tafadhali fahamu kwamba tafsiri za kiotomatiki zinaweza kuwa na makosa au upungufu wa usahihi. Hati ya asili katika lugha yake halisi inapaswa kuchukuliwa kama chanzo cha mamlaka. Kwa taarifa muhimu, tafsiri ya kitaalamu inayofanywa na binadamu inapendekezwa. Hatutojibu kwa kuelewa vibaya au tafsiri potofu zinazotokea kutokana na matumizi ya tafsiri hii.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->