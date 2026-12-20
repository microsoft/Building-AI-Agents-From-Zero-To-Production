# Somo la 1: Muundo wa Wakala wa AI

Katika somo hili, utabuni msaidizi kwa ajili ya wiki ya kwanza ya kazi ya msanidi programu. Utachagua aina ya wakala, kuamua nani atawajibika kuelekeza kazi kati ya wataalamu, na kulinganisha kila kazi ya kuanza kazi na zana na data inayohitajika.

> **Kabla ya kuanza kozi.** Somo hili la kwanza linahusu dhana — hakuna msimbo wa kuendesha.
> Kuanzia [Somo la 2](../lesson-2-agent-development/README.md) na kuendelea utahitaji: usajili wa **Azure
> ulio na ufikiaji wa** Microsoft Foundry **ulio na**, muundo **`gpt-5.1` uliowekwa**
> (`gpt-5-codex` kwa kazi za usimbaji), **Python 3.12+**, na **Azure CLI**
> (`az login`). Angalia [Mahitaji Yako](../README.md#what-you-need) katika README ya kozi kwa
> orodha kamili na viungo.

## Mawakala wa AI ni Nini?

![Mawakala wa AI ni Nini?](../../../translated_images/sw/what-are-ai-agents.47a544a1d03481ab.webp)

Wakala hutumia modeli na maagizo kuamua jinsi ya kutekeleza kazi. Kwa mfano, mfanyakazi mpya akiuliza “Nani anasimamia timu yangu?”, wakala wa wafanyakazi anapaswa kutafuta jibu, wala asikisie.

- **Modeli na maagizo:** Modeli hutafsiri ombi; maagizo yake hufafanua kazi yake na wakati wa kutafuta taarifa kwenye saraka.
- **Zana:** Zana humwezesha wakala kufanya jambo nje ya modeli, kama vile kutafuta faili au kuuliza API kuhusu masuala yaliyo wazi.
- **Hali ya mazungumzo:** Hali huhifadhi muktadha kati ya zamu za mazungumzo. Kukumbuka jambo katika mazungumzo tofauti kunahitaji usanifu dhahiri wa kuhifadhi na kupata taarifa; hakufanyiki kiotomatiki.

## Kuchagua aina ya wakala

Kabla ya kuchagua zana, amua ni sehemu gani ya wakala unayohitaji kuwajibikia. Microsoft inaeleza aina za mawakala
ndani ya kila jukwaa, kwa hivyo wakala wa maelekezo wa Foundry na wakala tamko wa Microsoft 365
si majina yanayoweza kutumika badala ya kila moja. Anza na swali hili la uzalishaji: **nani anamiliki uratibu
na mazingira ya utekelezaji — Microsoft au wewe?** Uratibu ni mantiki inayochagua mwito unaofuata wa modeli,
zana, mtaalamu au hatua ya idhini. Kukaribishwa kwa usimamizi hakumaanishi lazima Microsoft imiliki
mantiki hiyo: wakala aliyokaribishwa huendesha msimbo wako kwenye miundombinu inayosimamiwa na Foundry.

### Anza na jukwaa na mpaka wa umiliki

Tumia muhtasari huu kulinganisha kiwango cha udhibiti na hali yako ya kuanza kazi, badala ya
kuchagua chaguo linalonyumbulika zaidi kama desturi.

| Jukwaa na chaguo | Unachotoa | Nani anamiliki uratibu na utekelezaji? | Lichague wakati |
|---|---|---|---|
| **Foundry Agent Service: wakala wa maelekezo** | Modeli, maagizo na zana zinazotumika, zilizohifadhiwa kama usanidi wenye matoleo | Foundry huendesha wakala na kuratibu modeli na zana zake; wewe huiita kupitia Responses API | Maagizo na zana zinazotumika zinatosha kwa kazi hiyo, bila msimbo maalum wa mazingira ya utekelezaji |
| **Foundry Agent Service: wakala wa maelekezo unaotumia sauti** | Usanidi wa wakala wa sauti | Foundry husimamia uratibu; wateja huunganisha kupitia Voice Live | Unahitaji mazungumzo ya sauti ya wakati halisi bila kukaribisha uratibu wa sauti |
| **Foundry Agent Service: wakala aliyokaribishwa** | Msimbo na mfumo wako, vilivyofungwa kama kontena | Unamiliki mantiki ya programu; Foundry hutoa sehemu ya mwisho, utambulisho, uwezo wa kuongeza ukubwa, vipindi na ufuatiliaji | Unahitaji uratibu maalum, programu za kati, hali, matawi ya mtiririko, idhini ya binadamu au mitiririko ya mawakala wengi |
| **Microsoft 365 Copilot: wakala tamko** | Maagizo, maarifa na vitendo | Copilot hutoa mratibu na modeli zake, bila hitaji la kukaribisha injini ya ziada | Unataka kupanua Copilot ndani ya uratibu wake uliopo na vidhibiti vya Microsoft 365 |
| **Microsoft 365 Copilot: wakala wa injini maalum** | Modeli na uratibu wako | Unamiliki injini na kupanga ukaribishaji nje ya Microsoft 365 | Unahitaji mitiririko changamano au inayojiendesha, au ushirikiano kati ya mawakala |

Kozi hii inatumia **Microsoft Foundry**. Wakala aliyokaribishwa anaweza kutumia Microsoft Agent Framework,
LangGraph, OpenAI Agents SDK au mfumo mwingine; kontena ndiyo mpaka wa usambazaji,
si sharti la kutumia maktaba fulani ya uratibu. Ustahimilivu wa mawakala waliokaribishwa wanaoendesha kazi kwa muda mrefu
ulipatikana kwa jumla tarehe **28 Oktoba 2026**. Upatikanaji huo haumaanishi kwamba kila
programu inastahimili hitilafu kiotomatiki: jumuisha urejeshaji na udhibiti wa vitendo vinavyojirudia katika usanifu wako.

Kutumia **Responses API moja kwa moja** ni chaguo jingine iwapo programu yako inamiliki
ufafanuzi na haihitaji rasilimali ya wakala iliyohifadhiwa. Usichanganye mtindo huo na kusambaza
wakala wa maelekezo wenye matoleo au programu iliyokaribishwa. Mitiririko ya kazi tamko ya Foundry (ya hakikisho) iliondolewa
tarehe **1 Desemba 2026**; kwa mitiririko mipya ya kazi maalum, tumia uratibu unaotegemea msimbo kwa kutumia Microsoft
Agent Framework ndani ya wakala aliyokaribishwa.

### Chukulia Microsoft Copilot harness kama chaguo la mazingira ya utekelezaji

The **Microsoft Copilot harness** hutoa mzunguko wa wakala unaosimamiwa na Microsoft. Huchagua hatua kadiri
kazi inavyoendelea, huita zana, hutumia stadi zinazoweza kutumika tena, hufanya kazi na faili katika mazingira salama na
hukabidhi kazi zenye mipaka kwa mawakala wasaidizi waliojengewa ndani. Si aina ya nne ya wakala wa Foundry.

Katika Foundry, harness ilianza **hakikisho la umma tarehe 28 Oktoba 2026**. Ichague kwa
**wakala wa maelekezo** anayehitaji kazi za hatua nyingi za zana, stadi, faili au amri bila kuifanya
timu yako iendeshe mzunguko huo. Rasilimali hiyo hubaki kuwa wakala wa maelekezo, unaoitwa kupitia sehemu ya mwisho ya
Responses API mahususi kwa wakala. Uwezo wake unajumuisha zana za mfumo wa faili, shell, upataji wa wavuti na mawakala wasaidizi;
stadi zilizofungashwa katika `SKILL.md` folda, na zana za MCP zinazooana. Kila mazungumzo huwa na
nafasi tofauti ya kazi iliyo katika mazingira salama.

> **Jambo kuu:** Katika Foundry, chagua Microsoft Copilot harness **(ya hakikisho)** tu wakati
> wa kuunda wakala; kubadilisha wakala uliopo hakutumiki. Kutumia modeli yako mwenyewe
> hakutumiki katika mazingira haya ya utekelezaji. Microsoft haipendekezi hakikisho hili kwa kazi za uzalishaji.

Linganisha mazingira haya mawili ya utekelezaji katika [maabara ya wakala uliohifadhiwa](../lesson-2-agent-development/saved-agents/README.md):
kwanza iulize wakala wa kawaida wa maelekezo atoe orodha hakiki, kisha iulize harness ihifadhi moja na kuisoma katika zamu inayofuata.

Copilot Studio pia hutoa Microsoft Copilot harness sambamba na harness yake ya kawaida.
Uandishi kwa lugha ya kawaida **(wa hakikisho)** huchukua nafasi ya uandishi dhahiri wa mada; stadi huchukua nafasi ya
zana za maelekezo, na hooks huchukua nafasi ya mada kwa tabia za mzunguko wa maisha. Inajumuisha Code
Interpreter asilia na kumbukumbu **(ya hakikisho)**, kwa malipo yanayotegemea matumizi katika **Copilot Credits**.
Hakikisho la kuboresha la **(Studio)** linaweza kuunda wakala mpya wa harness kutoka kwa wakala wa kawaida; usidhani
kwamba mipaka ya uteuzi wa Foundry inatumika vivyo hivyo katika majukwaa yote.

### Tenganisha maamuzi ya uzalishaji

Chagua mzunguko unaosimamiwa na Microsoft ikiwa tabia zinazotumika zinatosha. Chagua wakala aliyokaribishwa
unapohitaji kumiliki mfumo, uratibu, programu za kati, vitegemezi au modeli ya mchakato.
Katika hali zote mbili, kagua utambulisho, ruhusa za zana, mipaka ya idhini, ufuatiliaji na gharama kabla ya
usambazaji. Mazingira ya utekelezaji yanayosimamiwa hayaondoi jukumu lako la kuwajibikia vitendo vya zana zako.

Kwa watumiaji wa Microsoft 365, mawakala tamko hurithi vidhibiti vya usalama, uzingatiaji na
AI Inayowajibika vya Microsoft 365. Mawakala wa injini maalum hukupa udhibiti lakini huacha wajibu wa usalama
na uzingatiaji wa injini yako ukiwa kwako. Mawakala wa Foundry pia wanaweza kuchapishwa kwenye Microsoft
Teams na Microsoft 365 Copilot: mahali watumiaji wanapokutana na wakala hakuamui nani anamiliki injini yake.

> **Jambo kuu:** Unataka Microsoft iendeshe mzunguko wa maamuzi? Chagua wakala tamko au wakala wa
> maelekezo wa Foundry; zingatia hakikisho la Copilot harness **(la hakikisho)** katika Foundry baada tu ya kukubali masharti yake ya
> hakikisho. Unahitaji kumiliki mzunguko huo? Chagua wakala wa injini maalum au wakala aliyokaribishwa wa Foundry.

### Kwa nini kozi hii inatumia wakala aliyokaribishwa

Wakala Wako wa Kuanza Kazi kwa Wasanidi Programu unajumuisha majukumu ya **Utafutaji wa Wafanyakazi**, **Mapendekezo ya Kazi** na
**Msaidizi wa Msimbo** . Microsoft Agent Framework hukuwezesha kumiliki uelekezaji wao,
makabidhiano na uratibu wa mawakala wengi badala ya kutegemea mzunguko usiobadilika unaosimamiwa. **Hii ndiyo
sababu ya Somo la 4 kusambaza wakala aliyokaribishwa.** Usambazaji huo huanza kimakusudi na wakala mmoja anayetumia zana
kwa utafutaji wa wafanyakazi, mafunzo na usimbaji, si mtiririko kamili wa kazi za wataalamu; Masomo ya 2–3
hufundisha makabidhiano, na Somo la 7 huongeza mawakala wenza waliounganishwa kupitia mtandao. Wakala aliyokaribishwa huhifadhi njia hiyo ya kuelekea kwenye uratibu maalum
bila kukuhitaji usimamie miundombinu ya ukaribishaji wewe mwenyewe.

## Matumizi ya Wakala Wetu wa AI

![Tunajenga Nini?](../../../translated_images/sw/what-are-we-building.1ff3b9a752eb8570.webp)

Katika kozi hii, tutajenga programu ya Wakala wa AI inayowasaidia wasanidi programu wapya kuanza kazi katika Timu yetu ya Uendelezaji wa Mawakala wa AI!

Kabla ya kufanya kazi yoyote ya uendelezaji, hatua ya kwanza ya kuunda programu ya Wakala wa AI yenye mafanikio ni kufafanua hali zilizo wazi zinazoeleza jinsi tunavyotarajia watumiaji wetu wafanye kazi na Mawakala wetu wa AI.

Kwa programu hii, tutashughulikia hali hizi:

**Hali ya 1**:  Mfanyakazi mpya anajiunga na shirika letu na anataka kujua zaidi kuhusu timu aliyojiunga nayo na jinsi ya kuwasiliana nao.

**Hali ya 2:** Mfanyakazi mpya anataka kujua kazi ya kwanza iliyo bora zaidi kwake kuanza kuifanyia kazi.

**Hali ya 3:** Mfanyakazi mpya anataka kukusanya nyenzo za kujifunzia na sampuli za msimbo zitakazomsaidia kuanza kukamilisha kazi hii.

## Kutambua Zana na Huduma

Sasa kwa kuwa tumeunda hali hizi, hatua inayofuata ni kuzihusisha na zana na huduma ambazo mawakala wetu wa AI watahitaji ili kukamilisha kazi hizi.

Mchakato huu ni sehemu ya Uhandisi wa Muktadha, kwani tutazingatia kuhakikisha kwamba Mawakala wetu wa AI wana muktadha unaofaa kwa wakati unaofaa ili kukamilisha kazi.

Hebu tushughulikie kila hali moja baada ya nyingine na tutumie usanifu mzuri wa kiwakala kwa kuorodhesha kazi, zana na matokeo yanayotarajiwa ya kila wakala.

![Muundo wa Wakala](../../../translated_images/sw/agent-design.07edb7ae37f47803.webp)

### Hali ya 1 - Wakala wa Utafutaji wa Wafanyakazi

**Kazi** -   Kujibu maswali kuhusu wafanyakazi wa shirika, kama vile tarehe ya kuajiriwa, timu ya sasa, eneo na cheo cha mwisho.

**Zana** - Hifadhi ya data ya orodha ya sasa ya wafanyakazi na chati ya muundo wa shirika

**Matokeo** - Kuweza kupata taarifa kutoka kwenye hifadhi ya data ili kujibu maswali ya jumla kuhusu shirika na maswali mahususi kuhusu wafanyakazi.

### Hali ya 2 - Wakala wa Mapendekezo ya Kazi

**Kazi** - Kulingana na uzoefu wa mfanyakazi mpya wa uendelezaji programu, kupendekeza masuala 1–3 ambayo mfanyakazi mpya anaweza kuyafanyia kazi.

**Zana** - GitHub MCP Server ili kupata masuala yaliyo wazi na kuunda wasifu wa msanidi programu

**Matokeo** - Kulinganisha michango ya hivi karibuni ya msanidi programu inayoonekana na masuala yaliyo wazi katika hazina anayoitaja. Ikiwa historia inayopatikana ni fupi mno kutoa pendekezo, kueleza kinachokosekana.

### Hali ya 3 - Wakala Msaidizi wa Msimbo

**Kazi** - Kutegemea Masuala Yaliyo Wazi yaliyopendekezwa na Wakala wa "Mapendekezo ya Kazi", kufanya utafiti, kutoa nyenzo na kuzalisha vijisehemu vya msimbo ili kumsaidia mfanyakazi.

**Zana** - Microsoft Learn MCP ili kupata nyenzo; modeli ya usimbaji ili kuzalisha vijisehemu maalum vya msimbo.

**Matokeo** - Ukiomba usaidizi zaidi wa usimbaji, mtiririko wa kazi hutumia Microsoft Learn MCP ili
kupata nyenzo, kisha hukabidhi kazi kwa Wakala wa Usimbaji ili azalishe vijisehemu pamoja na maelezo.
Sampuli ya usimbaji iliyotolewa huzalisha msimbo kwa kutumia modeli; haiendeshi msimbo huo katika Code
Interpreter.

## Kubuni Usanifu wa Programu Yetu ya Wakala

Sasa kwa kuwa tumefafanua kila mmoja wa Mawakala wetu, hebu tuunde mchoro wa usanifu utakaotusaidia kuelewa jinsi kila wakala atakavyofanya kazi pamoja na kivyake kulingana na kazi:

![Usanifu wa Wakala](../../../translated_images/sw/agent-architecture.4fd5efa371e77a3c.webp)

Katika Somo la 2, wakala wa mapendekezo ya kazi za GitHub huendeshwa kivyake. Nakili suala lililopendekezwa kwenye mtiririko wa kazi wa kuanza kazi ikiwa unataka usaidizi wa kulitafiti au kuliandikia msimbo. Mtiririko wenyewe wa kazi huelekeza kati ya wataalamu wa wafanyakazi, mafunzo na usimbaji.

## Hatua Zinazofuata

Sasa kwa kuwa tumebuni kila wakala na mfumo wetu wa kiwakala, tuendelee na somo linalofuata ambako tutaunda kila mmoja wa mawakala hawa!

## Nyenzo

- [Muhtasari wa Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Mawakala wa maelekezo katika Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Kutumia Microsoft Copilot harness pamoja na mawakala wa maelekezo (hakikisho)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Tangazo la Microsoft Copilot harness na ustahimilivu wa mawakala waliokaribishwa](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Mawakala wanaotumia Microsoft Copilot harness katika Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Linganisha mawakala tamko na mawakala wa injini maalum kwa Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Ujumuishaji wa Microsoft Agent Framework na Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Kuondolewa kwa mitiririko ya kazi tamko ya Foundry na uhamishaji](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/workflow#migration-guide)
- [Ustahimilivu kwa mawakala waliokaribishwa wanaoendesha kazi kwa muda mrefu](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/long-running-agent-resilience)

---

**Inayofuata:** [Somo la 2 — Uendelezaji wa Wakala](../lesson-2-agent-development/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Kionyozo**:
Hati hii imetafsiriwa kwa kutumia huduma ya tafsiri ya AI [Co-op Translator](https://github.com/Azure/co-op-translator). Ingawa tunajitahidi kupata usahihi, tafadhali fahamu kwamba tafsiri za kiotomatiki zinaweza kuwa na makosa au upungufu wa usahihi. Hati ya asili katika lugha yake halisi inapaswa kuchukuliwa kama chanzo cha mamlaka. Kwa taarifa muhimu, tafsiri ya kitaalamu inayofanywa na binadamu inapendekezwa. Hatutojibu kwa kuelewa vibaya au tafsiri potofu zinazotokea kutokana na matumizi ya tafsiri hii.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->