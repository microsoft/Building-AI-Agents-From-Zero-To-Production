# Somo la 1: Muundo wa Wakala wa AI

Katika somo hili, utabuni msaidizi kwa ajili ya wiki ya kwanza ya msanidi programu kazini. Utachagua aina ya wakala, utaamua nani anasimamia uelekezaji kati ya wataalamu, na utalinganisha kila kazi ya kumkaribisha mfanyakazi mpya na zana na data inayohitajika.

> **Kabla ya kuanza kozi.** Somo hili la kwanza linahusu dhana — hakuna msimbo wa kutekeleza.
> Kuanzia [Somo la 2](../lesson-2-agent-development/README.md) na kuendelea utahitaji: usajili wa **Azure
> ulio na ufikiaji wa** na ufikiaji wa **Microsoft Foundry**, uliowekwa **`gpt-5.1` muundo**
> (`gpt-5-codex` kwa kazi za upangaji programu), **Python 3.12+**, na **Azure CLI**
> (`az login`). Tazama [Mahitaji](../README.md#what-you-need) katika README ya kozi ili upate
> orodha kamili na viungo.

## Mawakala wa AI ni Nini?

![Mawakala wa AI ni Nini?](../../../translated_images/sw/what-are-ai-agents.47a544a1d03481ab.webp)

Wakala hutumia muundo na maagizo kuamua jinsi ya kutekeleza kazi. Kwa mfano, mfanyakazi mpya akiuliza “Nani anasimamia timu yangu?”, wakala wa wafanyakazi anapaswa kutafuta jibu badala ya kubahatisha.

- **Muundo na maagizo:** Muundo hutafsiri ombi; maagizo yake yanaeleza kazi yake na wakati wa kuangalia saraka.
- **Zana:** Zana huwezesha wakala kufanya jambo nje ya muundo, kama vile kutafuta faili au kuuliza API kuhusu masuala yaliyo wazi.
- **Hali ya mazungumzo:** Hali huhifadhi muktadha kati ya zamu za mazungumzo. Kukumbuka jambo katika mazungumzo tofauti kunahitaji usanifu dhahiri wa uhifadhi na urejeshaji; hakufanyiki kiotomatiki.

## Kuchagua aina ya wakala

Kabla ya kuchagua zana, amua ni kiasi gani cha wakala unachohitaji kusimamia. Microsoft inaeleza aina za mawakala
ndani ya kila jukwaa, kwa hiyo wakala wa prompt wa Foundry na wakala elekezi wa Microsoft 365
si majina yanayoweza kubadilishana. Anza na swali hili la uzalishaji: **nani anamiliki uratibu
na mazingira ya utekelezaji — Microsoft au wewe?** Uratibu ni mantiki inayochagua mwito unaofuata wa muundo,
zana, mtaalamu au hatua ya idhini. Kupangishwa kunakosimamiwa haimaanishi lazima Microsoft imiliki
mantiki hiyo: wakala aliyopangishwa huendesha msimbo wako kwenye miundombinu inayosimamiwa na Foundry.

### Anza na jukwaa na mpaka wa umiliki

Tumia muhtasari huu kulinganisha kiwango cha udhibiti na hali yako ya kumkaribisha mfanyakazi mpya, badala ya
kuchagua chaguo linalobadilika zaidi kwa chaguomsingi.

| Jukwaa na chaguo | Unachotoa | Nani anamiliki uratibu na utekelezaji? | Lichague wakati |
|---|---|---|---|
| **Foundry Agent Service: wakala wa prompt** | Muundo, maagizo na zana zinazotumika, zilizohifadhiwa kama usanidi wenye matoleo | Foundry huendesha wakala na kuratibu muundo na zana zake; wewe humwita kupitia Responses API | Maagizo na zana zinazotumika zinatosha kwa kazi hiyo, bila msimbo maalum wa mazingira ya utekelezaji |
| **Foundry Agent Service: wakala wa prompt unaotumia sauti** | Usanidi wa wakala wa sauti | Foundry husimamia uratibu; wateja huunganisha kupitia Voice Live | Unahitaji mawasiliano ya sauti ya wakati halisi bila kupangisha uratibu wa sauti |
| **Foundry Agent Service: wakala aliyopangishwa** | Msimbo na mfumo wako, vilivyofungwa kama kontena | Unamiliki mantiki ya programu; Foundry hutoa endpoint, utambulisho, uongezaji wa uwezo, vipindi na uangalizi | Unahitaji uratibu maalum, middleware, hali, matawi ya mtiririko, idhini za binadamu au mtiririko wa mawakala wengi |
| **Microsoft 365 Copilot: wakala elekezi** | Maagizo, maarifa na vitendo | Copilot hutoa mratibu na miundo yake, bila kuhitaji kupangisha injini ya ziada | Unataka kupanua Copilot ndani ya uratibu na vidhibiti vyake vya Microsoft 365 vilivyopo |
| **Microsoft 365 Copilot: wakala wa injini maalum** | Miundo na uratibu wako | Unamiliki injini na kupanga upangishaji nje ya Microsoft 365 | Unahitaji mtiririko changamano au unaojiendesha, au ushirikiano kati ya mawakala |

Kozi hii inatumia **Microsoft Foundry**. Wakala aliyopangishwa anaweza kutumia Microsoft Agent Framework,
LangGraph, OpenAI Agents SDK au mfumo mwingine; kontena ndilo mpaka wa usambazaji,
si sharti la kutumia maktaba fulani ya uratibu. Ustahimilivu wa muda mrefu kwa mawakala
waliopangishwa ulipatikana kwa ujumla tarehe **28 Oktoba 2026**. Upatikanaji huo haumfanyi kila
programu kuwa imara kiotomatiki: jumuisha urejeshaji na ushughulikiaji wa vitendo vinavyojirudia katika usanifu wako.

Kupiga simu kwa **Responses API moja kwa moja** ni chaguo jingine pale programu yako inapomiliki
ufafanuzi na haihitaji rasilimali ya wakala iliyohifadhiwa. Usichanganye muundo huo na kusambaza
wakala wa prompt wenye matoleo au programu iliyopangishwa. Mitiririko elekezi ya Foundry (ya onyesho la kuchunguzwa) ilikomeshwa
tarehe **1 Desemba 2026**; kwa mitiririko mipya maalum, tumia uratibu unaotegemea msimbo kupitia Microsoft
Agent Framework katika wakala aliyopangishwa.

### Chukulia mfumo wa uendeshaji wa Microsoft Copilot kama chaguo la mazingira ya utekelezaji

Mfumo wa uendeshaji wa **Microsoft Copilot** hutoa mzunguko wa wakala unaosimamiwa na Microsoft. Huchagua hatua kadiri
kazi inavyoendelea, huitisha zana, hutumia ujuzi unaoweza kutumika tena, hushughulikia faili katika mazingira yaliyotengwa na
hukabidhi kazi zenye mipaka kwa mawakala wadogo waliojengewa ndani. Si aina ya nne ya wakala wa Foundry.

Katika Foundry, mfumo wa uendeshaji uliingia kwenye **hakiki ya umma tarehe 28 Oktoba 2026**. Uchague kwa
**wakala wa prompt** anayehitaji kazi za hatua nyingi kwa zana, ujuzi, faili au amri bila kuhitaji timu yako
kusimamia mzunguko huo. Rasilimali hubaki kuwa wakala wa prompt, anayeitwa kupitia endpoint yake maalum ya
Responses API. Uwezo wake unajumuisha zana za mfumo wa faili, shell, utafutaji wa wavuti na mawakala wadogo,
zana za ujuzi zilizofungashwa katika `SKILL.md` folda, na zana za MCP zinazooana. Kila mazungumzo huwa na
nafasi ya kazi tofauti iliyotengwa.

> **Jambo muhimu:** Katika Foundry, chagua mfumo wa uendeshaji wa Microsoft Copilot **(wa onyesho la kuchunguzwa)** tu wakati
> wa kuunda wakala; kubadilisha wakala uliopo hakutumiki. Kutumia modeli yako mwenyewe hakutumiki
> katika mazingira haya ya utekelezaji. Microsoft haipendekezi hakiki hii kwa matumizi ya uzalishaji.

Linganisha mazingira haya mawili ya utekelezaji katika [maabara ya mawakala waliohifadhiwa](../lesson-2-agent-development/saved-agents/README.md):
kwanza muulize wakala wa prompt wa chaguomsingi atoe orodha ya ukaguzi, kisha muulize mfumo wa uendeshaji uhifadhi moja na uisome kwenye zamu inayofuata.

Copilot Studio pia hutoa mfumo wa uendeshaji wa Microsoft Copilot pamoja na mfumo wake wa kawaida.
Uandishi kwa lugha ya kawaida **(wa onyesho la kuchunguzwa)** unachukua nafasi ya uandishi dhahiri wa mada; ujuzi huchukua nafasi ya
zana za prompt, na hooks huchukua nafasi ya mada kwa tabia ya mzunguko wa maisha. Unajumuisha Code
Interpreter asilia na kumbukumbu **(ya onyesho la kuchunguzwa)**, kwa malipo yanayotegemea matumizi katika **Copilot Credits**.
Uboreshaji wa Studio **(wa onyesho la kuchunguzwa)** unaweza kuunda wakala mpya wa mfumo wa uendeshaji kutoka kwa wakala wa kawaida; us
idhani kuwa mipaka ya uchaguzi wa Foundry inatumika vivyo hivyo katika majukwaa yote.

### Tenganisha maamuzi ya uzalishaji

Chagua mzunguko unaosimamiwa na Microsoft ikiwa tabia zinazotumika zinatosha. Chagua wakala aliyopangishwa
unapohitaji kumiliki mfumo, uratibu, middleware, vitegemezi au muundo wa mchakato.
Katika hali zote mbili, kagua utambulisho, ruhusa za zana, mipaka ya idhini, ufuatiliaji na gharama kabla ya
kusambaza. Mazingira ya utekelezaji yanayosimamiwa hayaondoi wajibu wako kuhusu vitendo vya zana zako.

Kwa watumiaji wa Microsoft 365, mawakala elekezi hurithi vidhibiti vya usalama, uzingatiaji na
AI inayowajibika vya Microsoft 365. Mawakala wa injini maalum hukupa udhibiti, lakini jukumu la usalama
na uzingatiaji wa injini yako hubaki kwako. Mawakala wa Foundry pia wanaweza kuchapishwa kwenye Microsoft
Teams na Microsoft 365 Copilot: mahali watumiaji wanapokutana na wakala hakubainishi nani anamiliki injini yake.

> **Jambo muhimu:** Unataka Microsoft iendeshe mzunguko wa maamuzi? Chagua wakala elekezi au wakala wa
> prompt wa Foundry; fikiria kutumia mfumo wa uendeshaji wa Copilot **(wa onyesho la kuchunguzwa)** katika Foundry baada tu ya kukubali masharti yake ya
> hakiki. Unahitaji kumiliki mzunguko huo? Chagua wakala wa injini maalum au wakala wa Foundry aliyopangishwa.

### Kwa nini kozi hii inatumia wakala aliyopangishwa

Wakala wetu wa Kumkaribisha Msanidi Programu Mpya unajumuisha majukumu ya **Kutafuta Wafanyakazi**, **Kupendekeza Kazi** na
**Msaidizi wa Msimbo** Microsoft Agent Framework hukuwezesha kumiliki uelekezaji wao,
makabidhiano na uratibu wa mawakala wengi badala ya kutegemea mzunguko usiobadilika unaosimamiwa. **Hii ndiyo
sababu ya Somo la 4 kusambaza wakala aliyopangishwa.** Usambazaji huo huanza kimakusudi na wakala mmoja anayetumia zana, anayeshughulikia utafutaji wa wafanyakazi, kujifunza na upangaji programu, si mtiririko kamili wa wataalamu; Masomo ya 2–3
hufundisha makabidhiano, na Somo la 7 huongeza wenzao waliounganishwa kwa mtandao. Wakala aliyopangishwa hudumisha njia hiyo ya uratibu maalum
bila kukulazimisha kusimamia miundombinu ya upangishaji mwenyewe.
bila kukuhitaji usimamie miundombinu ya upangishaji mwenyewe.

## Matumizi ya Wakala Wetu wa AI

![Tunajenga Nini?](../../../translated_images/sw/what-are-we-building.1ff3b9a752eb8570.webp)

Katika kozi hii, tutajenga programu ya Wakala wa AI inayowasaidia wasanidi programu wapya kujiunga na Timu yetu ya Uundaji wa Mawakala wa AI!

Kabla ya kuanza kazi yoyote ya uundaji, hatua ya kwanza ya kuunda programu yenye mafanikio ya Wakala wa AI ni kufafanua hali zilizo wazi kuhusu jinsi tunavyotarajia watumiaji wetu washirikiane na Mawakala wetu wa AI.

Kwa programu hii, tutashughulikia hali hizi:

**Hali ya 1**:  Mfanyakazi mpya anajiunga na shirika letu na anataka kujua zaidi kuhusu timu aliyojiunga nayo na jinsi ya kuwasiliana nayo.

**Hali ya 2:** Mfanyakazi mpya anataka kujua ni kazi gani bora ya kwanza anapaswa kuanza nayo.

**Hali ya 3:** Mfanyakazi mpya anataka kukusanya nyenzo za kujifunzia na sampuli za msimbo zitakazomsaidia kuanza kutekeleza kazi hii.

## Kubainisha Zana na Huduma

Sasa kwa kuwa tumebuni hali hizi, hatua inayofuata ni kuziunganisha na zana na huduma ambazo mawakala wetu wa AI watahitaji ili kutekeleza kazi hizi.

Mchakato huu ni sehemu ya Uhandisi wa Muktadha, kwa kuwa tutalenga kuhakikisha Mawakala wetu wa AI wanapata muktadha unaofaa kwa wakati unaofaa ili kutekeleza kazi.

Hebu tuchunguze kila hali moja baada ya nyingine na tufanye usanifu mzuri wa kiwakala kwa kuorodhesha kazi, zana na matokeo yanayotarajiwa ya kila wakala.

![Muundo wa Wakala](../../../translated_images/sw/agent-design.07edb7ae37f47803.webp)

### Hali ya 1 - Wakala wa Kutafuta Wafanyakazi

**Kazi** -   Kujibu maswali kuhusu wafanyakazi wa shirika, kama vile tarehe ya kuanza kazi, timu ya sasa, eneo na nafasi ya mwisho.

**Zana** - Hifadhi data ya orodha ya sasa ya wafanyakazi na chati ya shirika

**Matokeo** - Kuweza kupata taarifa kutoka kwenye hifadhi ya data ili kujibu maswali ya jumla kuhusu shirika na maswali mahususi kuhusu wafanyakazi.

### Hali ya 2 - Wakala wa Kupendekeza Kazi

**Kazi** - Kwa kutegemea uzoefu wa msanidi programu mpya, kupendekeza masuala 1–3 ambayo anaweza kuyafanyia kazi.

**Zana** - Seva ya GitHub MCP ya kupata masuala yaliyo wazi na kuunda wasifu wa msanidi programu

**Matokeo** - Kulinganisha commits za hivi karibuni zinazoonekana za msanidi programu na masuala yaliyo wazi katika hifadhi anayobainisha. Ikiwa historia inayopatikana ni fupi mno kutoa pendekezo, eleza taarifa zinazokosekana.

### Hali ya 3 - Wakala Msaidizi wa Msimbo

**Kazi** - Kwa kutegemea Masuala Yaliyo Wazi yaliyopendekezwa na wakala wa “Kupendekeza Kazi”, kufanya utafiti, kutoa nyenzo na kutengeneza vipande vya msimbo vya kumsaidia mfanyakazi.

**Zana** - Microsoft Learn MCP ya kutafuta nyenzo; muundo wa upangaji programu wa kutengeneza vipande maalum vya msimbo.

**Matokeo** - Ukiomba usaidizi zaidi wa upangaji programu, mtiririko wa kazi hutumia Microsoft Learn MCP ili
kutafuta nyenzo, kisha hukabidhi kazi kwa Wakala wa Upangaji Programu ili atengeneze vipande vya msimbo pamoja na maelezo.
Sampuli ya upangaji programu iliyotolewa hutengeneza msimbo kwa kutumia muundo; haiutekelezi msimbo huo katika Code
Interpreter.

## Usanifu wa Programu Yetu ya Wakala

Sasa kwa kuwa tumefafanua kila mmoja wa Mawakala wetu, hebu tutengeneze mchoro wa usanifu utakaotusaidia kuelewa jinsi kila wakala atakavyoshirikiana na wengine au kufanya kazi kivyake, kutegemea kazi husika:

![Usanifu wa Wakala](../../../translated_images/sw/agent-architecture.4fd5efa371e77a3c.webp)

Katika Somo la 2, mfumo wa kupendekeza kazi za GitHub huendeshwa kivyake. Nakili suala lililopendekezwa kwenye mtiririko wa kumkaribisha mfanyakazi mpya ikiwa unataka msaada wa kulitafiti au kulifanyia upangaji programu. Mtiririko wenyewe huelekeza kazi kati ya wataalamu wa wafanyakazi, kujifunza na upangaji programu.

## Hatua Zinazofuata

Sasa kwa kuwa tumebuni kila wakala na mfumo wetu wa kiwakala, tuendelee na somo linalofuata ambako tutatengeneza kila mmoja wa mawakala hawa!

## Nyenzo

- [Muhtasari wa Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Mawakala wa prompt katika Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Tumia mfumo wa uendeshaji wa Microsoft Copilot pamoja na mawakala wa prompt (hakiki)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Tangazo la mfumo wa uendeshaji wa Microsoft Copilot na ustahimilivu wa mawakala waliopangishwa](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Mawakala wanaotumia mfumo wa uendeshaji wa Microsoft Copilot katika Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Linganisha mawakala elekezi na mawakala wa injini maalum wa Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Muunganisho wa Microsoft Agent Framework na Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Kukomeshwa kwa mitiririko elekezi ya Foundry na uhamishaji](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/workflow#migration-guide)
- [Ustahimilivu kwa mawakala waliopangishwa wanaotekeleza kazi kwa muda mrefu](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/long-running-agent-resilience)

---

**Inayofuata:** [Somo la 2 — Uundaji wa Wakala](../lesson-2-agent-development/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Kionyozo**:
Hati hii imetafsiriwa kwa kutumia huduma ya tafsiri ya AI [Co-op Translator](https://github.com/Azure/co-op-translator). Ingawa tunajitahidi kupata usahihi, tafadhali fahamu kwamba tafsiri za kiotomatiki zinaweza kuwa na makosa au upungufu wa usahihi. Hati ya asili katika lugha yake halisi inapaswa kuchukuliwa kama chanzo cha mamlaka. Kwa taarifa muhimu, tafsiri ya kitaalamu inayofanywa na binadamu inapendekezwa. Hatutojibu kwa kuelewa vibaya au tafsiri potofu zinazotokea kutokana na matumizi ya tafsiri hii.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->