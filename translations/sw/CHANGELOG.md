# Kumbukumbu ya Mabadiliko

Mabadiliko yote mashuhuri ya **Building AI Agents from Zero to Production** yameandikwa hapa.

Muundo huu unatokana na [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
Kozi hii ni mtaala unaoendelea kubadilika badala ya kifurushi cha programu chenye matoleo, kwa hivyo maingizo yamepangwa
kulingana na tarehe ambayo seti ya mabadiliko iliwekwa badala ya nambari ya toleo la kisemantiki.

## 11 Desemba 2026

- Ilisasisha picha msingi ya umma ya dev-container kuwa
  `mcr.microsoft.com/devcontainers/python:3-3.12-bookworm`, huku ikihifadhi
  mazingira ya uendeshaji ya Python 3.12 ya kozi na kubana waziwazi toleo kuu la picha.
- Iliongeza majaribio ya CI yanayounda dev container nzima, kuendesha amri yake ya usanidi,
  kukagua vitegemezi na kuendesha seti ya majaribio ya mzizi kama `vscode` mtumiaji asiye root.
  Jaribio la mkataba lisilotumia mtandao huzuia masasisho ya picha kubadilisha Python kimyakimya
  bila kusasisha matriki ya CI ya kozi.

## 10 Desemba 2026

- Iliongeza [Lesson 8: Hosted Agents on Your Own AKS Cluster](./lesson-8-hosted-agents-on-aks/README.md)
  kwa **chaguo la** preview la kutumia AKS yako mwenyewe. Linaeleza wakati wa kulichagua, modeli ya pamoja ya uendeshaji
  na utambulisho, vikwazo vya preview (ikiwemo kutoweza kusambaza msimbo wa chanzo, kwa hivyo
  picha ya kontena inahitajika), mitandao na ruhusa, pamoja na mwongozo wa kusambaza, kuomba na kufuatilia
  utekelezaji. Lina sampuli ya wakala inayotumia kontena yenye `azure.yaml` inayotumia
  `agentHosting`, na `aks_preflight.py` zana ya nje ya mtandao inayokagua kundi la AKS kulingana na
  mahitaji yaliyoandikwa. Pia imejumuisha `aks-hosted-agents` ujuzi na majaribio ya nje ya mtandao. Wakala wa sampuli na picha yake ya kontena
  vilijaribiwa dhidi ya usambazaji halisi wa `gpt-5.1` nje ya AKS.
  Utoaji wa rasilimali za kundi, usambazaji kwenye AKS na ufuatiliaji vinafuata Microsoft Learn na
  sampuli rasmi, na havijajaribiwa kuanzia mwanzo hadi mwisho kwa sababu vinahitaji usajili uliowezeshwa kwa preview na
  nodi za Kata zinazotozwa.
- Iliongeza [maabara ya wakala wa vidokezo iliyohifadhiwa na ya mfumo wa majaribio wa Microsoft Copilot](./lesson-2-agent-development/saved-agents/README.md).
  Wanafunzi wanaweza kulinganisha ufafanuzi wa vidokezo wenye matoleo, mfumo wa majaribio wa preview wenye
  eneo la kazi la faili kwa kila mazungumzo, na mazingira yaliyopo ya uendeshaji ya Python yaliyopangishwa. Sampuli ya mfumo huwezesha kusoma faili/na kuandika
  bila kuwezesha amri za ganda, uchukuaji wa maudhui kutoka wavuti au mawakala wadogo.
- Ilisasisha sampuli zinazoweza kuendeshwa ili kutumia vipengele vya SDK vinavyooana na vilivyobandikwa matoleo. Ilirekebisha usajili wa DevUI,
  uorodheshaji wa hifadhi ya vekta, ingizo za tathmini, usambazaji uliopangishwa, uchezaji upya wa mazungumzo ya ChatKit,
  ugunduzi wa Toolbox ulioidhinishwa na ushughulikiaji wa/maombi na majibu ya A2A.
- Ilipanua [CI ya kozi](./README.md#validate-the-samples) kutoka uundaji wa byte na viungo vya hati zilizobadilishwa
  hadi majaribio ya mikataba ya wakati wa utekelezaji, ukaguzi wa frontend, miundo ya kontena inayoanzisha mawakala wa Lesson 4 waliopangishwa
  na mawakala wa AKS wa Lesson 8, ukaguzi wa ufafanuzi wa azd na Markdown yote inayodumishwa.
  Maombi ya kuvuta na uendeshaji wa kila wiki hauhitaji vitambulisho vya Azure. Jaribio tofauti la mkono linaweza
  kulenga usambazaji uliopo wa wakala aliyepangishwa, wa vidokezo chaguomsingi au wa mfumo wa majaribio unaodhibitiwa. Mitiririko ya kazi ya GitHub Actions
  hukaguliwa kwa actionlint, ikijumuisha violezo vya usambazaji na tathmini vya Lesson 13.
  Uendeshaji wa kwanza kwenye GitHub uligundua kasoro mbili ambazo hazikuonekana kwenye uendeshaji wa ndani: lychee 0.24 iliweka upya kifurushi chake cha
  kumbukumbu, kwa hivyo kikagua viungo kilihamishiwa kwenye `lychee-action` 2.9.0, na uchunguzi wa kontena
  sasa hujaribu tena hitilafu yoyote ya muunganisho, kwa sababu Docker kwenye Linux hukata muunganisho wa mlango uliochapishwa
  hadi seva iliyo ndani ya kontena ianze kusikiliza.
- Ilipanua Dependabot zaidi ya GitHub Actions hadi seti saba za mahitaji ya Python zenye matoleo yaliyobandikwa, frontend ya ChatKit
  na picha msingi za kontena. Masasisho huwekwa katika maombi ya kuvuta ya kila wiki, baada ya
  kipindi cha kusubiri cha siku saba, ili mtiririko wa uthibitishaji wa kozi uyajaribu kabla ya kuyaunganisha.
- Ilisasisha mnyororo wa zana uliothibitishwa kuwa **azd 1.40.2** na **kiendelezi cha Foundry agents 1.3.1**
  (kilichokuwepo awali `1.0.0-beta.22`). Maombi ya kuvuta hujaribu matoleo hayo yaliyobandikwa. Uendeshaji wa kila wiki pia hujaribu
  azd mpya zaidi na `azd ext install microsoft.foundry`, ambayo ndiyo njia ya usakinishaji inayofundishwa na masomo
  , ili toleo jipya la juu lionekane humo kabla halijawafikia wanafunzi. Kifurushi cha
  `microsoft.foundry` kiendelezi cha Beta cha tathmini hakijumuishi
  (`azure.ai.evaluations`, kinachotumiwa na `azd ai eval`) au kiendelezi cha Beta cha seti ya data
  (`azure.ai.dataset`, kinachotumiwa na `azd ai dataset`); masomo yanavyovihitaji huvisakinisha waziwazi.
  Uendeshaji wa usakinishaji safi ulibaini kuwa amri za seti ya data za usafishaji wa Lesson 9 hazikufaulu ukaguzi wa
  hati hadi kiendelezi hicho kilipobandikwa toleo.
- Iliongeza majaribio ya mikataba ya hazina yasiyotumia mtandao (`tests/test_repository_contracts.py`). Kuendesha ukaguzi wa CI
  dhidi ya faili ya manifesti iliyovunjwa kimakusudi kulionyesha kuwa `azd ai agent doctor --local-only` ha
  hakikishi kuwa sehemu ya kuanzia ya msimbo wa usambazaji ipo, kwa hivyo majaribio hukagua folda ya mradi, sehemu ya kuanzia, Dockerfile na vigeu vilivyoandikwa katika kila ufafanuzi wa azd.
  Pia hushindwa ikiwa seti ya majaribio haijaunganishwa kwenye CI, na hukagua misimbo chanzo ili kubaini modeli zilizoondolewa, wateja wa zamani na vitambulisho au siri halisi.
  Kila kanuni ilithibitishwa kushindwa baada ya kosa kupandikizwa kimakusudi bila kuchapisha thamani iliyolingana.
  Kila kanuni ilithibitishwa kushindwa baada ya kosa kupandikizwa kimakusudi bila kuchapisha thamani iliyolingana.
- Iliongeza ukaguzi wa hati, `.github/scripts/check_azd_docs.py`, unaotatua `azd` amri katika
  mifano ya Markdown na vizuizi vya GitHub Actions `run:` dhidi ya `--help`ya CLI iliyosakinishwa, na hushindwa
  inapokutana na amri ndogo au bendera isiyojulikana. Huendeshwa kwenye CI dhidi ya matoleo ya viendelezi yaliyobandikwa katika
  `.github/azd-extensions.txt`, na kila wiki dhidi ya toleo jipya zaidi, ili bendera iliyobadilishwa jina igunduliwe
  kabla mwanafunzi hajaitumia. Uendeshaji wa mwisho wa ndani, katika usanidi safi wa azd wenye viendelezi vilivyobandikwa pekee,
  ulikagua amri 337 (za kipekee 64) bila amri zilizopitwa na wakati. Jaribio la awali
  lilikuwa na makosa sita yaliyopandikizwa, na yote sita yaliripotiwa.
- Ilieleza mzunguko wa maisha wa modeli na kuongeza ukaguzi wa kila wiki. Microsoft Learn inaorodhesha `gpt-5-codex` kuondolewa kwa
  tarehe 17 Machi 2027 na `gpt-5.1` tarehe 13 Julai 2027, kwa hivyo README ya mzizi na `AGENTS.md` sasa hufahamisha hivyo na
  kueleza jinsi ya kuhamia kwenye modeli mpya zaidi. `.github/scripts/check_model_lifecycle.py` husoma ratiba ya
  kuondolewa ya Learn, hupata kila modeli inayotajwa na misimbo chanzo, na kutoa onyo siku 180 kabla ya kuondolewa na
  hushindwa siku 60 kabla. Huendeshwa kwa ratiba ya kila wiki badala ya kwenye maombi ya kuvuta. Modeli za kozi
  zenyewe hazijabadilishwa na bado zinahitaji uamuzi kabla ya tarehe hizo.
- Ilijaribu Lessons 1–7 dhidi ya mradi halisi wa Microsoft Foundry (`gpt-5.1`) na kurekebisha matatizo yaliyogunduliwa.
  Mteja wa Lesson 7 sasa husoma Kadi ya Wakala ya A2A kabla ya kuita seva, na seva hairudii tena
  jibu la mwisho. Jaribio la kwanza la wakala wa Lesson 4 aliyepangishwa dhidi ya mazingira halisi lilijibu ombi lisilohusiana,
  kwa hivyo maagizo yake ya upeo yamebana zaidi na seti nzima ya majaribio sasa inafaulu. Sampuli moja ya
  Lesson 2 inayohitaji tokeni binafsi ya GitHub haikuendeshwa, na hatua za Lesson 5 za kutumia hifadhi yako mwenyewe na
  mwenyeji wa uwezo hazikujaribiwa katika mazingira halisi.
- Iliongeza [Lesson 9: Agent Optimizer](./lesson-9-agent-optimizer/README.md) (ya preview), ikiwa na mzunguko wa
  uboreshaji unaoongozwa na tathmini na ukaguzi wa wagombea. Chaguo bora katika jaribio halisi liliongeza alama iliyopimwa
  lakini likakariri mno seti ndogo ya data, kwa hivyo somo linahitaji tathmini ya data iliyotengwa kabla ya matumizi.
- Iliongeza [Lesson 10: Routines](./lesson-10-routines/README.md) (ya preview), ikiwa na uendeshaji wa mawakala ulioratibiwa na
  unaowashwa na matukio, historia ya uendeshaji, usimamizi wa mzunguko wa maisha na usafishaji. Ratiba za mara moja na za cron za dakika tano
  zilijaribiwa katika mazingira halisi; njia zinazoanzishwa na matukio zimeandikwa lakini hazijathibitishwa.
- Iliongeza [Lesson 11: Voice Agents](./lesson-11-voice-agents/README.md), inayohusu njia ya sauti inayodhibitiwa ya GA
  na mipaka ya preview kuhusu realtime, simu na vipengele vinavyohusiana. Wateja wa maandishi yaliyochapwa na WAV
  walijaribiwa katika mazingira halisi; `azd deploy` safi na ingizo la maikrofoni bado havijathibitishwa.
- Iliongeza [Lesson 12: Production Monitoring](./lesson-12-production-monitoring/README.md), inayohusu
  ufuatiliaji wa Application Insights, KQL na tathmini endelevu. Hoja za mwisho zilizochujwa za uendeshaji, ujazo na
  makosa ziliendeshwa tena katika mazingira halisi na huhesabu mara moja tu vipindi vya wakala vya upande wa seva.
- Iliongeza [Lesson 13: CI/CD kwa Mawakala](./lesson-13-agent-cicd/README.md), ikiwa na violezo vya GitHub Actions
  vya ukaguzi wa maombi ya kuvuta nje ya mtandao, majaribio ya hatua ya awali, vizuizi vya tathmini, uendelezaji na urejeshaji.
  Amri zilirudiwa dhidi ya mradi wa muda; wala uendeshaji uliopangishwa na GitHub wala
  `azd pipeline config` hazikufanywa.
- Iliongeza [Lesson 14: Memory and Skills](./lesson-14-memory-and-skills/README.md) (ya preview), inayohusu
  kumbukumbu kati ya mazungumzo, utengaji wa watumiaji, ufutaji wa kumbukumbu na ujuzi unaoweza kutumika tena wenye matoleo. Mitiririko ya kazi ya
  SDK ilijaribiwa katika mazingira halisi; `azd ai skill` shughuli za CLI bado hazijathibitishwa.

## 2 Desemba 2026

### Iliongeza
- **Kuchagua aina ya wakala** katika Lesson 1: mawakala wa vidokezo wa Foundry, wa vidokezo vinavyotegemea sauti na waliopangishwa;
  miito ya moja kwa moja ya Responses API; mawakala declarative na custom engine wa Microsoft 365 Copilot; na
  mfumo wa majaribio wa Microsoft Copilot kama chaguo la mazingira ya uendeshaji, si aina nyingine ya wakala.
- Viunganishi vifupi katika Lessons 4–7 vinavyoeleza kwa nini Developer Onboarding Agent hutumia wakala
  aliyepangishwa, jinsi visanduku vya zana vinavyofanya kazi katika aina mbalimbali za mawakala, na tofauti kati ya mawakala wadogo waliojengewa ndani na wenzao wa A2A wa mtandao.
- Ulinganisho wa uzalishaji, kipengee cha orodha ya ukaguzi wa usimamizi wa mazingira ya uendeshaji na zoezi la kuainisha hali
  katika Lesson 5, pamoja na viungo vya vyanzo vya sasa katika kila somo.

### Ilibadilisha
- Ilithibitisha usasishaji kwa kulinganisha na nyaraka za Microsoft kuhusu **2 Desemba 2026**. Microsoft
  Copilot harness katika Foundry bado iko katika hali ya **(preview)**, na chaguo la kuunda pekee, bila usaidizi wa
  kutumia modeli yako mwenyewe wala pendekezo la matumizi ya uzalishaji.
- Ilitofautisha uboreshaji wa Copilot Studio wa **(preview)**, unaounda wakala mpya wa harness kutoka kwa wakala
  wa kawaida, na chaguo la mazingira ya uendeshaji la Foundry la kuunda pekee.
- Ilirekebisha mwongozo wa zamani: **Azure AI User → Foundry User**, bila malipo/ufuatiliaji unaoendelea kila wakati →
  telemetri iliyosanidiwa waziwazi inayoweza kutozwa, uhamishaji unaoendelea → sampuli ambayo tayari
  imehamishwa, na madai kuhusu Code Interpreter → sampuli ya usimbaji iliyosafirishwa inayotumia modeli pekee.
- Ilitenganisha mitandao ya faragha na chaguo la msingi la hifadhi ya/kawaida: BYO virtual networking
  inaauni vyote viwili. Ilihifadhi tofauti kati ya Hosted Agent na Capability Host.
- Ilitaja dondoo za awali za Toolbox SDK kuwa za kihistoria au za kuonyesha tu, na kuunganisha mwongozo wa sasa wa usimamizi
  bila kubadilisha sampuli za msimbo au vitegemezi vilivyobandikwa. Ilifafanua kuwa mwongozo wa uhamishaji
  unarekodi saini za SDK za Julai badala ya matoleo ya sasa ya vitegemezi.
- Ilibadilisha kishikilia nafasi cha README ya mzizi kuhusu chaguo za upangishaji za baadaye kwa muhtasari wa aina za mawakala na
  kubadilisha mwongozo wa kuondolewa kwa GitHub Models uwe katika wakati uliopita.
- Ilirekebisha viungo vilivyohamishwa vya rasilimali za ChatKit na A2A, ikaunganisha nyaraka za Learn MCP badala ya
  mwisho wake wa kiprogramu, na kuondoa kipengee kisichokuwepo cha mpango wa utekelezaji kutoka Lesson 4.

### Imeacha kutumika / Imeondolewa
- **Mitiririko ya kazi ya declarative ya Foundry (ya preview) iliondolewa tarehe 1 Desemba 2026.** Tumia uratibu unaotegemea msimbo
  kwa kutumia Microsoft Agent Framework ndani ya wakala aliyepangishwa. Hii haimaanishi kuwa mitiririko ya kazi ya Agent
  Framework imeondolewa. Tazama [mwongozo wa uhamishaji wa huduma](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/workflow#migration-guide).
  `MIGRATION-GUIDE.md` bado ni rejeleo la SDK la Julai 2026, si mwongozo wa mabadiliko ya huduma.

## 13 Julai 2026

### Iliongeza
- **Usafi wa hazina kwa kushiriki hadharani** — iliimarisha `.gitignore` kwa kutumia sehemu maalum ya
  Python / notebooks / siri / OS (lahaja za faili za mazingira, `.pytest_cache/`, `.mypy_cache/`,
  `.ruff_cache/`, `.ipynb_checkpoints/`, `*.egg-info/`)huku kila kitu kikisalia `*.env.example`
  kimefuatiliwa. Iliongeza hii `CHANGELOG.md`, `AGENTS.md` mwongozo wa wakala/wa wachangiaji na ujuzi wa kozi
  faili.

### Ilibadilisha
- Iliandaa hazina kwa ajili ya kushiriki hadharani: iliondoa vitambulisho binafsi na vya mazingira halisi
  (kama majina ya akaunti, mradi, kikundi cha rasilimali na utambulisho) kutoka kwenye nyaraka zilizochapishwa, na kuhamisha ripoti ya ndani ya
  usasishaji/wa uchanganuzi wa mapengo nje ya hazina (muhtasari wake kwa wanafunzi upo katika
  kumbukumbu hii ya mabadiliko).

## [2026 Foundry modernisation]

Usasishaji kamili wa kiufundi, istilahi na mtaala uliolinganishwa na jukwaa la
**Microsoft Foundry 2026** . Tazama `MIGRATION-GUIDE.md` kwa maelezo ya uhamishaji wa kiwango cha msimbo.

### Iliongeza
- **Lesson 5 – Mawakala Waliopangishwa kwa Uzalishaji** (`lesson-5-hosted-agents-production/`): Hosted Agents dhidi ya
  Capability Hosts, Cosmos DB yako mwenyewe / ya Storage / AI Search, kumbukumbu na uhifadhi wa nyuzi za mazungumzo,
  mitiririko ya kazi ya idhini ya Hosted MCP, na orodha ya ukaguzi wa usimamizi.
- **Lesson 6 – Microsoft Toolbox** (`lesson-6-toolbox/`): fafanua zana mara moja na uzisimamie
  katikati, pamoja na sampuli inayoweza kuendeshwa ya kuzitumia (`toolbox_agent.py`) inayofikia kisanduku cha zana kupitia
  mwisho mmoja wa MCP.
- **Lesson 7 – Mawakala Wengi na A2A** (`lesson-7-multi-agent-a2a/`): weka wakala wazi kupitia
  Agent-to-Agent (A2A) protocol (`a2a_server.py`) na utumie wakala wa mbali kama rika
  (`a2a_client.py`). Ilithibitishwa moja kwa moja kuanzia mwanzo hadi mwisho.
- **Wakala wa Mapendekezo ya Kazi** (`lesson-2-agent-development/task-recommendation-agent.py`):
  hutekeleza Hali ya 2 ya Somo la 1 kwa kutumia seva ya mbali ya GitHub MCP kama zana.
- **Hati ya usanidi wa hifadhi ya vekta** (`setup_vector_store.py`): huunda na kujaza hifadhi ya vekta
  ambayo wakala wa kutafuta wafanyakazi hutegemea (iliyorejelewa awali lakini haikuwepo).
- **Jaribio la CI + kizuizi tuli** (`.github/workflows/smoke-test-hosted-agent.yml`): kazi ya `static` huendeshwa
  `py_compile` na markdown-link-check kwa kila PR/push; kazi ya `smoke` huendesha kitendo cha Jaribio la AI
  dhidi ya wakala mwenyeji aliyowekwa (OIDC, `workflow_dispatch`).
- **Mahitaji ya awali na mwongozo wa usanidi** vimeongezwa kwa kila somo na kwenye README ya msingi
  (Python 3.12+, `az login`, mwongozo wa modeli, gharama na usafishaji).
- **Hati kuu mpya**: `MIGRATION-GUIDE.md`.

### Mabadiliko
- **Kubadilisha chapa**: *Azure AI Foundry* → **Microsoft Foundry** katika kozi nzima.
- **Uhamishaji wa SDK** hadi kwenye uso wa sasa wa Microsoft Agent Framework — sampuli sasa hutumia
  `agent-framework` `1.2.0` pamoja na `FoundryChatClient` na **Responses API**, kuchukua nafasi ya
  ya awali `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` mifumo.
- **Matoleo ya utegemezi yaliyofungwa**: `requirements.txt` sasa hufunga matoleo ya `agent-framework`, `agent-framework-foundry`
  na vifurushi vinavyohusiana badala ya kusakinisha matoleo ya awali yasiyofungwa, hivyo kufanya sampuli ziweze kurudiwa.
- **Vigezo vya mazingira** vimeoanisha katika `deploy.py`, `agent.yaml`, `main.py` na
  `.env.example` faili.
- Michoro ya usanifu ya README na hali za matumizi za wakala/zimeandikwa upya ili zilingane na msimbo uliotolewa.

### Imerekebishwa
- Kiungo kilichoharibika kwenye README ya msingi hadi Somo la 4 kimerekebishwa (`lesson-4-agentdeployment`).
- README ya Somo la 3 iliyokuwa tupu hapo awali imeandikwa (tathmini + uangalizi).
- Imebadilisha `asyncio.get_event_loop().run_until_complete` muundo uliopitwa na wakati katika
  wakala wa mapendekezo ya kujifunza.

### Iliyopitwa na wakati / Imeondolewa
- Matumizi yote ya **GPT-4o / GPT-4.1** modeli yameondolewa. Sampuli za gumzo na tathmini sasa hutumia
  **gpt-5.1**; sampuli za uandishi wa msimbo hutumia **gpt-5-codex**.
- Imeelezwa kuwa **GitHub Models** inasitishwa (Julai 30, 2026); kozi hutumia modeli zote
  kupitia Microsoft Foundry na haitegemei GitHub Models.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Kionyozo**:
Hati hii imetafsiriwa kwa kutumia huduma ya tafsiri ya AI [Co-op Translator](https://github.com/Azure/co-op-translator). Ingawa tunajitahidi kupata usahihi, tafadhali fahamu kwamba tafsiri za kiotomatiki zinaweza kuwa na makosa au upungufu wa usahihi. Hati ya asili katika lugha yake halisi inapaswa kuchukuliwa kama chanzo cha mamlaka. Kwa taarifa muhimu, tafsiri ya kitaalamu inayofanywa na binadamu inapendekezwa. Hatutojibu kwa kuelewa vibaya au tafsiri potofu zinazotokea kutokana na matumizi ya tafsiri hii.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->