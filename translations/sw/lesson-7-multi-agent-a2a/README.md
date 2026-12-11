# Somo la 7: Uratibu wa Mawakala Wengi na Mawakala-kwa-Mawakala (A2A)

Na [Somo la 6](../lesson-6-toolbox/README.md) unaweza kuunda zana zinazosimamiwa na mawakala wanaopangishwa.
Lakini mifumo halisi mara chache hutumia **wakala** mmoja. Unapopanua mfumo, unaunganisha **mawakala** wengi — baadhi unawamiliki
, baadhi wanamilikiwa na timu nyingine, na baadhi wanaoendeshwa katika mashirika mengine kabisa. Somo hili linahusu
jinsi mawakala wanavyofanya kazi **pamoja**.

Tayari ulikutana na aina moja ya usanifu wa mawakala wengi katika
[ya Somo la 2 `agent-orchestration.py`](../lesson-2-agent-development/README.md): muundo wa **makabidhiano**
, ambapo wakala wa uchujaji huelekeza kazi kwa wataalamu **ndani ya mchakato mmoja**. Somo hili linapanda
ngazi moja juu — hadi **Mawakala-kwa-Mawakala (A2A)**, itifaki iliyo wazi kwa mawakala wanaoendeshwa kama huduma huru za
**mtandao** na kuwasiliana kati yao kuvuka mipaka ya michakato, timu na mashirika.

## Malengo ya Kujifunza

Mwishoni mwa somo hili utaweza:

- Eleza tofauti kati ya **uratibu ndani ya mchakato** (wa/makabidhiano) na
  **mawasiliano ya (Mawakala-kwa-Mawakala)** , na kuchagua inayofaa.
- Eleza vipengele vya msingi vya A2A: **Kadi ya Wakala**, **ujuzi**, **kazi**, na **ugunduzi**.
- **Weka** wakala wa Microsoft Agent Framework kama huduma ya A2A kwa kutumia `A2AExecutor`.
- **Tumia** wakala wa mbali kama rika la mtandao kwa kutumia `A2AAgent`.
- Tumia masuala ya biashara kwa A2A: **usalama, utambulisho, usimamizi, uangalizi na gharama**.

---

## Mahitaji ya Awali

1. Umekamilisha [Somo la 2](../lesson-2-agent-development/README.md) (uundaji na uratibu wa mawakala).
2. Kwa **seva**, mradi wa **Microsoft Foundry** wenye `gpt-5-codex` uwekaji, na
   **Azure CLI** iliyoingia `az login`. Mteja wa ndani hahitaji vitambulisho vya Azure.
3. **Python 3.12+** ikiwa na vitegemezi vya kozi vilivyosakinishwa (`python -m pip install -r requirements.txt`
   kutoka kwenye mzizi wa hazina). Ki `agent-framework-a2a` **adapta** bado iko katika toleo la awali; mfano hutumia
   SDK ya A2A Python ya toleo la 1.x pamoja na nyongeza yake `http-server` na Uvicorn kuhudumia HTTP.
4. Weka `FOUNDRY_PROJECT_ENDPOINT` kwenye mzizi `.env`. Ikiwa uwekaji wako wa uandishi wa msimbo una
   jina maalum, weka `FOUNDRY_CODING_MODEL` kwa jina hilo; chaguo-msingi ni `gpt-5-codex`.

---

## 1. Njia mbili ambazo mawakala hufanya kazi pamoja

Hakuna muundo mmoja tu wa "mawakala wengi". Chagua unaolingana na **mpaka wako**:

| Muundo | Mahali mawakala wanapoendeshwa | Jinsi wanavyounganishwa | Tumia wakati |
|---------|------------------|------------------|----------|
| **Mtiririko / wa** (Somo la 2) | Mchakato mmoja, msingi mmoja wa msimbo | Grafu ya ndani ya kumbukumbu (`HandoffBuilder`, `WorkflowBuilder`) | Unamiliki mawakala wote na unawapeleka pamoja. |
| **Mawakala-kwa-Mawakala (A2A)** (somo hili) | Huduma tofauti, mizunguko tofauti ya maisha | Itifaki **ya A2A iliyo wazi** kupitia HTTP, hugunduliwa kupitia **Kadi za Wakala** | Mawakala wanamilikiwa na timu tofauti/au mashirika, hupimwa kivyao, au huandikwa kwa mifumo tofauti. |

Makabidhiano yanahusu **uelekezaji ndani ya programu**. A2A inahusu **kuunganisha mawakala kama
huduma huru** — sawa na mabadiliko kutoka miito ya vitendaji hadi huduma ndogo.

Uratibu maalum wa mawakala wengi na rika za A2A za mtandao unazounda hapa vinaendana na njia ya
**mawakala wanaopangishwa** katika Foundry; Microsoft 365 Copilot **mawakala wa injini maalum** pia hutumia
hali za mawakala-kwa-mawakala.
Kiunzi cha Microsoft Copilot **(cha onyesho la kuchungulia)** katika Foundry kinaweza kukasimu kazi kwa mawakala wadogo waliojengewa ndani, lakini
huo si mpaka sawa na rika za A2A za mtandao zilizowekwa kivyao.
Ya Foundry [zana ya A2A inayosimamiwa](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent)
ni njia tofauti ya **kupiga** simu kwa mawakala wa mbali: `a2a` itifaki ya 1.0 inapatikana kwa jumla;
`a2a_preview` itifaki ya 0.3 bado iko katika onyesho la kuchungulia. Hapa unaendesha **seva na mteja mwenyewe**;
hakuna kati ya hizo inayowekwa na mfano.

```mermaid
flowchart LR
    subgraph INPROC["In-process orchestration (Lesson 2)"]
        T[Triage] --> E[Employee Search]
        T --> L[Learning]
        L --> C[Coding]
    end

    subgraph A2A["Agent-to-Agent (this lesson)"]
        O[Orchestrator Agent] -->|A2A protocol| S1[Coding Assistant<br/>Team A · own URL]
        O -->|A2A protocol| S2[HR Agent<br/>Team B · own URL]
        O -->|A2A protocol| S3[Partner Agent<br/>another org]
        S1 -.publishes.-> AC[(Agent Card)]
    end
```

> **Zinaunganishwa.** Kiorchestreta unachounda kwa `HandoffBuilder` kinaweza kuwa na **mawakala wa mbali wa A2A**
> kama washiriki — uelekezaji wa ndani ya mchakato kwenda kwenye huduma zinazoendeshwa popote.

---

## 2. Vipengele vya msingi vya A2A

A2A ni **itifaki iliyo wazi** (isiyohusu Microsoft pekee), kwa hiyo wakala wa A2A anaweza kutumiwa na Microsoft
Agent Framework, LangGraph, msimbo maalum, au mfumo wa kampuni nyingine. Dhana nne ni muhimu:

- **Kadi ya Wakala** — hati ndogo ya JSON, iliyochapishwa kwenye
  `/.well-known/agent-card.json`, inayotangaza **jina, maelezo, URL, toleo,
  ujuzi na uwezo wake**. Hivi ndivyo mteja **anavyogundua** kile ambacho wakala wa mbali anaweza kufanya.
- **Ujuzi** — mambo yaliyotangazwa ambayo wakala anaweza kufanya (`id`, `name`, `description`, `tags`,
  `examples`). Wateja (na modeli) hutumia hivi kuamua kama wamwite.
- **Kazi** — huduma inaweza kurudisha ujumbe moja kwa moja au kufuatilia ombi kama **kazi** (iliyowasilishwa →
  inafanya kazi → imekamilika/imeshindwa). Seva hii hufuatilia kazi kwenye kumbukumbu na kuchapisha
  maandishi yake yanayotiririshwa kama **kipengee**: — matokeo ambayo mteja husoma kutoka kwenye kazi iliyokamilika.
- **Ugunduzi** — mteja anapopewa URL pekee, hupata Kadi ya Wakala na kujua jinsi ya kumwita wakala.

---

## 3. Weka wakala wazi kama huduma ya A2A — `a2a_server.py`

Upande wa **kujenga/kuhudumia** hufunika msaidizi wa usimbaji kwa `A2AExecutor`. Katika
[`a2a_server.py`](../../../lesson-7-multi-agent-a2a/a2a_server.py), `create_app(agent, url)` hufanya mambo mawili. Kwanza, Kadi yake ya Wakala
hutangaza `AgentInterface(url=url, protocol_binding="JSONRPC", protocol_version="1.0")`: mteja
hujifunza mahali pa kutuma ujumbe na jinsi ya kuusimba. Pili, seva huweka njia mbili:

```python
from a2a.server.request_handlers import DefaultRequestHandler
from a2a.server.routes import create_agent_card_routes, create_jsonrpc_routes
from a2a.server.tasks import InMemoryTaskStore
from starlette.applications import Starlette

# `agent`, `card`, and `FoundryTextExecutor` come from the server sample.
handler = DefaultRequestHandler(
    agent_executor=FoundryTextExecutor(agent, stream=True),
    task_store=InMemoryTaskStore(),
    agent_card=card,
)
app = Starlette(routes=[*create_agent_card_routes(card), *create_jsonrpc_routes(handler, "/")])
```

Ona kwamba msimbo wa wakala **haujabadilishwa** — `A2AExecutor` hubadilisha wakala wako uliopo ili ufuate itifaki.
Ya mfano `FoundryTextExecutor` huhifadhi kipengele kimoja cha mtiririko wa Responses: picha ya mwisho ya
maandishi **hubadilisha** vipande vilivyotiririshwa badala ya kuongeza jibu mara ya pili.
Kadi ya Wakala ndiyo inayoufanya **ugundulike** na mteja yeyote wa A2A.

---

## 4. Tumia wakala wa mbali — `a2a_client.py`

Upande wa **kutumia** huunganisha kwenye wakala wa mbali **kwa kutumia URL,**, hupata Kadi yake ya Wakala na kumwita
kama vile wakala wa ndani. Tazama [`a2a_client.py`](../../../lesson-7-multi-agent-a2a/a2a_client.py):

```python
import httpx
from a2a.client import A2ACardResolver
from agent_framework.a2a import A2AAgent

async with httpx.AsyncClient(timeout=60) as http:
    card = await A2ACardResolver(http, url).get_agent_card()
    async with A2AAgent(agent_card=card, http_client=http) as remote_agent:
        result = await remote_agent.run("Write a Python function that reverses a string.")
        print(result.text)
```

Hapa `url` kuna URL ya msingi ya seva inayoaminika. Kupitisha tu `url` kwa `A2AAgent` kungeunda
kadi ya chini kabisa badala ya kupata ile iliyochapishwa.

Hilo ndilo kusudi lote la A2A: kwa upande wa mpigaji, wakala wa mbali hufanya kazi kama wakala mwingine yeyote
`agent_framework` , kwa hiyo unaweza kumweka kwenye mtiririko wa kazi au kumkabidhi kazi — ingawa anaendeshwa
katika mchakato tofauti, kwenye mashine tofauti, na anamilikiwa na timu tofauti.

### Iendeshe mwanzo hadi mwisho

Tekeleza amri hizi kutoka **mzizi wa hazina**, ukitumia mazingira ya kozi kwenye vituo vyote viwili.

```bash
# Terminal 1 — leave the server running
python lesson-7-multi-agent-a2a/a2a_server.py

# Terminal 2 — discover and call it
python lesson-7-multi-agent-a2a/a2a_client.py "Write a Python function that reverses a string."
```

Utaona jibu la msaidizi wa usimbaji likifika kupitia itifaki ya A2A. Fungua
`http://localhost:9000/.well-known/agent-card.json` kwenye kivinjari ili kuona Kadi ya Wakala iliyochapishwa.
Ikiwa porti 9000 inatumika, badilisha zote mbili `A2A_PORT` na `A2A_SERVER_URL` katika `.env`. Iache `A2A_HOST`
kwenye loopback: onyesho hili **halina uthibitishaji**. Simamisha seva kwa Ctrl+C.

**Bila Azure:** endesha `python -m unittest discover -s tests -p test_toolbox_a2a.py`. Jaribio la A2A
huanzisha seva kwenye porti ya loopback inayopatikana, hugundua Kadi ya Wakala na kutuma ombi halisi la
JSON-RPC kupitia `A2AAgent`. Wakala wa matokeo yanayobainika huchukua nafasi ya wakala unaotegemea modeli pekee.

---

## 5. Masuala ya biashara

Kugeuza mawakala kuwa huduma za mtandao huleta masuala yale yale ya mfumo wowote uliosambazwa —
pamoja na machache mahususi kwa AI:

- **Utambulisho na uthibitishaji.** Kadi ya Wakala ya `security_schemes` na `security_requirements`
  **hufafanua**, lakini hazilazimishi uthibitishaji. Kabla ya kupeleka, tekeleza uthibitishaji na
  uidhinishe vitambulisho vya kazi na muktadha vya kila mpigaji. Wateja wanaweza kuambatisha vitambulisho kwa kutumia
  `auth_interceptor`; tumia HTTPS na URL za mawakala zinazoaminika kwa rika za mtandao.
- **Usimamizi.** Unganisha A2A na [Toolbox ya Somo la 6](../lesson-6-toolbox/README.md): wakala wa mbali
  anaweza kuchapishwa kama **zana ya A2A** ndani ya toolbox inayosimamiwa ili RBAC, uwekaji wa vitambulisho,
  na sera za vizuizi zitumike katikati.
- **Uangalizi.** Ombi sasa huvuka mipaka ya michakato, kwa hiyo eneza ufuatiliaji katika mwito wote.
  Washa [Uangalizi wa Foundry / OpenTelemetry](../lesson-3-agent-evals/README.md) kwenye **zote mbili** za
  kiorchestreta na kila wakala wa mbali ili upate ufuatiliaji mmoja wa mwanzo hadi mwisho.
- **Uwekaji matoleo.** Kadi ya Wakala ina `version`. Ishughulikie kama API: mabadiliko yanayoongeza uwezo ni salama;
  kuvunja mkataba wa ujuzi kunahitaji toleo jipya na kipindi cha uhamishaji kwa watumiaji.
- **Uaminifu.** Mawakala wa mbali hushindwa kivyao. Weka muda wa kusubiri (`A2AAgent(timeout=...)`) na
  shughulikia kushindwa kwa sehemu. `InMemoryTaskStore` hupoteza kazi seva inapowashwa upya; nakala za uzalishaji zinahitaji
  hifadhi ya pamoja, endelevu yenye ukaguzi wa umiliki.
- **Gharama.** Wakala wa mbali unaweza kufanya miito sifuri, mmoja au kadhaa ya modeli. Usambazaji kwa wengi unaweza kuzidisha matumizi ya tokeni
  ; pendelea kuelekeza kwa **wakala** mmoja anayefaa badala ya kutangaza kwa wengi.

Kwa wakala anayepaswa kuendeshwa baadaye kwa ratiba au tukio badala ya kumwita rika mara moja, tazama
[Somo la 10: taratibu](../lesson-10-routines/README.md) (onyesho la kuchungulia).

---

## Mazoezi ya Vitendo

1. **Ongeza huduma ya pili.** Nakili `a2a_server.py` ili kufichua wakala wa **employee-search** kwenye porti
   9001 ikiwa na Kadi ya Wakala na ujuzi wake. Endesha zote mbili, kisha mteja aziite zote.
2. **Panga rika za mbali.** Jenga `HandoffBuilder` (kiorchestrator kidogo) ambacho washiriki wake
   wanajumuisha wawili `A2AAgent`wanaoelekeza kwenye huduma zako mbili. Elekeza swali kwa wakala sahihi.
3. **Ilinde.** Ongeza `auth_interceptor` kwa mteja na uhitaji tokeni ya bearer kwenye seva.
   Nini huvunjika tokeni ikikosekana? Tokeni hiyo ungehifadhi wapi katika uzalishaji?
4. **Makabidhiano dhidi ya A2A.** Andika aya mbili fupi: ni lini ungeendelea kutumia makabidhiano ya ndani ya mchakato ya Somo la 2,
   na ni lini ugumu wa ziada wa A2A unahalalishwa? Toa mfano halisi wa kila moja.

---

## Rasilimali

- [Mawakala wa A2A wanaojipangisha — Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/hosting/self-hosting/a2a/)
- [Uwezo wa mtiririko wa kazi na uratibu wa mawakala wengi — Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/workflows/)
- [Uainishaji wa itifaki ya A2A](https://a2a-protocol.org/)
- [SDK ya A2A Python (`a2a-sdk`)](https://github.com/a2aproject/a2a-python)
- [Unganisha kwenye mwisho wa A2A kutoka Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent)
- [Muhtasari wa Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Mawakala wa prompt katika Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Tumia kiunzi cha Microsoft Copilot pamoja na mawakala wa prompt (on العرض ya kuchungulia)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Tangazo la kiunzi cha Microsoft Copilot na ustahimilivu wa mawakala wanaopangishwa](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Mawakala wanaotumia kiunzi cha Microsoft Copilot katika Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Linganisha mawakala wa deklarativi na wa injini maalum kwa Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Muunganisho wa Microsoft Agent Framework na Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Unganisha kwenye mawakala wa mbali wa A2A kwa Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/a2a)

---

**Iliyotangulia:** [Somo la 6 — Microsoft Toolbox](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Kionyozo**:
Hati hii imetafsiriwa kwa kutumia huduma ya tafsiri ya AI [Co-op Translator](https://github.com/Azure/co-op-translator). Ingawa tunajitahidi kupata usahihi, tafadhali fahamu kwamba tafsiri za kiotomatiki zinaweza kuwa na makosa au upungufu wa usahihi. Hati ya asili katika lugha yake halisi inapaswa kuchukuliwa kama chanzo cha mamlaka. Kwa taarifa muhimu, tafsiri ya kitaalamu inayofanywa na binadamu inapendekezwa. Hatutojibu kwa kuelewa vibaya au tafsiri potofu zinazotokea kutokana na matumizi ya tafsiri hii.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->