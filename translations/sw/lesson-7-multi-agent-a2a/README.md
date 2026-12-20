# Somo la 7: Uratibu wa Mawakala Wengi na Mawakala-kwa-Mawakala (A2A)

Na [Somo la 6](../lesson-6-toolbox/README.md) unaweza kuunda zana zinazosimamiwa na mawakala wenyeji.
Lakini mifumo halisi haitumii mara chache **wakala** . Unapopanua mfumo, unajumuisha **mawakala wengi** — baadhi yao unawa
miliki, baadhi wanamilikiwa na timu nyingine, na baadhi wanaendeshwa katika mashirika mengine kabisa. Somo hili linahusu
jinsi mawakala wanavyofanya kazi **pamoja**.

Tayari ulikutana na aina moja ya usanifu wa mawakala wengi katika
[Somo la 2 `agent-orchestration.py`](../lesson-2-agent-development/README.md): muundo wa **kukabidhi**
, ambapo wakala wa upangaji huelekeza kazi kwa wataalamu **ndani ya mchakato mmoja**. Somo hili linaenda
ngazi moja juu — hadi kwenye **Mawakala-kwa-Mawakala (A2A)**, , itifaki huria ya mawakala wanaoendesha huduma huru za
**mtandao** na kuitana katika mipaka ya michakato, timu na mashirika.

## Malengo ya Kujifunza

Mwisho wa somo hili utaweza:

- Kueleza tofauti kati ya **uratibu ndani ya mchakato** (kukabidhi/mitiririko ya kazi) na
  **mawasiliano ya Mawakala-kwa-Mawakala (A2A)** , na kuchagua inayofaa.
- Kueleza vipengele vya msingi vya A2A: **Kadi ya Wakala**, **ujuzi**, **majukumu**, na **ugunduzi**.
- **Kufichua** wakala wa Microsoft Agent Framework kama huduma ya A2A kwa kutumia `A2AExecutor`.
- **Kutumia** wakala wa mbali kama mshirika wa mtandao kwa kutumia `A2AAgent`.
- Kutumia masuala ya biashara kwa A2A: **usalama, utambulisho, usimamizi, ufuatiliaji na gharama**.

---

## Mahitaji ya Awali

1. Kukamilisha [Somo la 2](../lesson-2-agent-development/README.md) (uundaji na uratibu wa mawakala).
2. Kwa **seva**, mradi wa **Microsoft Foundry** wenye `gpt-5-codex` usanidi, na
   **Azure CLI** iliyothibitishwa kwa kutumia `az login`. Kiteja cha ndani hakihitaji vitambulisho vya Azure.
3. **Python 3.12+** na vitegemezi vya kozi vilivyosakinishwa (`python -m pip install -r requirements.txt`
   kutoka kwenye mzizi wa hazina). `agent-framework-a2a` **Kibadilishaji** bado kiko katika toleo la majaribio; sampuli hutumia
   A2A Python SDK ya 1.x pamoja na nyongeza yake ya `http-server` na Uvicorn ili kutoa huduma ya HTTP.
4. Weka `FOUNDRY_PROJECT_ENDPOINT` kwenye mzizi `.env`. Ikiwa usanidi wako wa coding una
   jina maalum, liweke kama `FOUNDRY_CODING_MODEL` jina hilo; chaguo-msingi ni `gpt-5-codex`.

---

## 1. Njia mbili ambazo mawakala hushirikiana

Hakuna muundo mmoja tu wa "mawakala wengi". Chagua unaolingana na **mpaka wako**:

| Muundo | Mahali mawakala wanapoendeshwa | Jinsi wanavyounganishwa | Tumia wakati |
|---------|------------------|------------------|----------|
| **Kukabidhi / Mtiririko wa kazi** (Somo la 2) | Mchakato mmoja, msingi mmoja wa msimbo | Grafu iliyo kwenye kumbukumbu (`HandoffBuilder`, `WorkflowBuilder`) | Unamiliki mawakala wote na unawapeleka pamoja. |
| **Mawakala-kwa-Mawakala (A2A)** (somo hili) | Huduma tofauti, mizunguko tofauti ya maisha | Huria **itifaki ya A2A** kupitia HTTP, na kugunduliwa kupitia **Kadi za Mawakala** | Mawakala wanamilikiwa na timu tofauti/mashirika, hukua kivyake, au huandikwa kwa mifumo tofauti. |

Kukabidhi kunahusu **uelekezaji ndani ya programu**. A2A inahusu **kuunganisha mawakala kama
huduma huru** — sawa na kuhamia kutoka miito ya vitendaji hadi huduma ndogo.

Uratibu maalum wa mawakala wengi na washirika wa A2A wa mtandao unaounda hapa unafuata njia ya
**wakala mwenyeji** katika Foundry; Microsoft 365 Copilot **mawakala wa injini maalum** pia huunga mkono
matukio ya wakala-kwa-wakala.
Mfumo wa Microsoft Copilot **(wa hakikisho)** katika Foundry unaweza kukabidhi kazi kwa mawakala wadogo waliojengewa ndani, lakini
hiyo si mpaka sawa na washirika huru wa A2A wa mtandao wanaowekwa kivyao.
Zana ya [A2A inayosimamiwa ya Foundry](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent)
ni njia tofauti ya **kuwaita** mawakala wa mbali: `a2a` ya itifaki 1.0 inapatikana kwa matumizi ya jumla;
`a2a_preview` ya itifaki 0.3 bado iko katika hakikisho. Hapa unaendesha **seva na kiteja mwenyewe**;
hakuna kati ya hizo inayowekwa na sampuli.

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

> **Zinaweza kuunganishwa.** Kiratibu unachounda kwa kutumia `HandoffBuilder` kinaweza kuwa na **mawakala wa mbali wa A2A**
> kama washiriki — uelekezaji wa ndani kwenda kwenye huduma zinazoendeshwa popote.

---

## 2. Vipengele vya msingi vya A2A

A2A ni **itifaki huria** (isiyohusishwa na Microsoft pekee), hivyo wakala wa A2A anaweza kutumiwa na Microsoft
Agent Framework, LangGraph, msimbo maalum, au mfumo wa kampuni nyingine. Dhana nne ni muhimu:

- **Kadi ya Wakala** — hati ndogo ya JSON, inayochapishwa kwenye
  `/.well-known/agent-card.json`, inayotangaza **jina, maelezo, URL, toleo,
  ujuzi na uwezo wa wakala**. Hivi ndivyo kiteja **hugundua** kile ambacho wakala wa mbali anaweza kufanya.
- **Ujuzi** — mambo yaliyotangazwa kuwa wakala anaweza kuyafanya (`id`, `name`, `description`, `tags`,
  `examples`). Viteja (na modeli) hutumia haya kuamua kama viite wakala huyo.
- **Majukumu** — huduma inaweza kurudisha ujumbe moja kwa moja au kufuatilia ombi kama **jukumu** (limewasilishwa →
  linatekelezwa → limekamilika/limeshindwa). Seva hii hufuatilia majukumu kwenye kumbukumbu na kuchapisha
  maandishi yanayotiririshwa kama **kizalia**: matokeo ambayo kiteja husoma kutoka kwenye jukumu lililokamilika.
- **Ugunduzi** — kiteja kilichopewa URL pekee hupata Kadi ya Wakala na kujua jinsi ya kumwita wakala.

---

## 3. Kufichua wakala kama huduma ya A2A — `a2a_server.py`

Upande wa **kuunda/na kutoa huduma** huunganisha msaidizi wa coding na `A2AExecutor`. Katika
[`a2a_server.py`](../../../lesson-7-multi-agent-a2a/a2a_server.py), `create_app(agent, url)` Kadi yake ya Wakala hufanya mambo mawili. Kwanza, hutangaza
tamko lake `AgentInterface(url=url, protocol_binding="JSONRPC", protocol_version="1.0")`: kiteja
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

Ona kwamba msimbo wa wakala **haujabadilika** — `A2AExecutor` hubadilisha wakala wako uliopo ili ufuate itifaki.
Sampuli hii `FoundryTextExecutor` huhifadhi kipengele kimoja cha mtiririko wa Responses: muhtasari wa mwisho wa
maandishi **huchukua nafasi ya** vipande vilivyotiririshwa badala ya kuongeza jibu mara ya pili.
Kadi ya Wakala ndiyo inayoufanya **ugundulike** na kiteja chochote cha A2A.

---

## 4. Kutumia wakala wa mbali — `a2a_client.py`

Upande wa **kutumia** huunganisha wakala wa mbali **kwa URL**, , hupata Kadi yake ya Wakala na kumwita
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

Hapa `url` ndipo URL msingi ya seva inayoaminika ilipo. Kupitisha `url` pekee `A2AAgent` kungeunda
kadi ya chini kabisa badala ya kupata ile iliyochapishwa.

Hiyo ndiyo hoja kuu ya A2A: kwa upande wa mpigaji, wakala wa mbali hufanya kazi kama wakala mwingine yeyote
`agent_framework` ili uweze kumweka kwenye mtiririko wa kazi au kumkabidhi kazi — ingawa anaendeshwa
katika mchakato tofauti, kwenye mashine tofauti, na anamilikiwa na timu tofauti.

### Iendeshe kuanzia mwanzo hadi mwisho

Tekeleza amri hizi kutoka kwenye **mzizi wa hazina**, ukitumia mazingira ya kozi kwenye vituo vyote viwili.

```bash
# Terminal 1 — leave the server running
python lesson-7-multi-agent-a2a/a2a_server.py

# Terminal 2 — discover and call it
python lesson-7-multi-agent-a2a/a2a_client.py "Write a Python function that reverses a string."
```

Utaona jibu la msaidizi wa coding likifika kupitia itifaki ya A2A. Fungua
`http://localhost:9000/.well-known/agent-card.json` kwenye kivinjari ili kuona Kadi ya Wakala iliyochapishwa.
Ikiwa port 9000 inatumika, badilisha zote mbili `A2A_PORT` na `A2A_SERVER_URL` katika `.env`. Iache `A2A_HOST`
kwenye loopback: onyesho hili halina **uthibitishaji**. Simamisha seva kwa Ctrl+C.

**Bila Azure:** endesha `python -m unittest discover -s tests -p test_toolbox_a2a.py`. Jaribio la A2A
huanzisha seva kwenye port ya loopback inayopatikana, hugundua Kadi ya Wakala, na kutuma ombi halisi la
JSON-RPC kupitia `A2AAgent`. Wakala wa matokeo yanayobainika huchukua nafasi ya wakala anayetumia modeli pekee.

---

## 5. Masuala ya biashara

Kubadilisha mawakala kuwa huduma za mtandao huleta masuala yale yale yanayopatikana katika mifumo yoyote iliyosambazwa —
pamoja na machache mahususi kwa AI:

- **Utambulisho na uthibitishaji.** Kadi ya Wakala ina `security_schemes` na `security_requirements`
  **vinavyoeleza**, lakini havilazimishi uthibitishaji. Kabla ya kupeleka, lazimisha uthibitishaji na
  uidhinishe jukumu na vitambulisho vya muktadha vya kila mpigaji. Viteja vinaweza kuongeza vitambulisho kwa kutumia
  `auth_interceptor`; tumia HTTPS na URL za mawakala zinazoaminika kwa washirika wa mtandao.
- **Usimamizi.** Changanya A2A na [Toolbox ya Somo la 6](../lesson-6-toolbox/README.md): wakala wa mbali
  anaweza kuchapishwa kama **zana ya A2A** ndani ya toolbox inayosimamiwa ili RBAC, uingizaji wa vitambulisho,
  na sera za vizuizi zitumike kwa pamoja.
- **Ufuatiliaji.** Ombi sasa huvuka mipaka ya michakato, kwa hiyo sambaza ufuatiliaji katika mwito wote.
  Washa [Ufuatiliaji wa Foundry / OpenTelemetry](../lesson-3-agent-evals/README.md) kwenye **zote** mbili:
  kiratibu na kila wakala wa mbali, ili upate ufuatiliaji mmoja wa mwanzo hadi mwisho.
- **Udhibiti wa matoleo.** Kadi ya Wakala ina `version`. Ichukulie kama API: mabadiliko ya kuongeza ni salama;
  kubadilisha mkataba wa ujuzi kunahitaji toleo jipya na muda wa kuhamia kwa watumiaji.
- **Uaminifu.** Mawakala wa mbali hushindwa kivyao. Weka muda wa kusubiri (`A2AAgent(timeout=...)`) na
  shughulikia kushindwa kwa sehemu. `InMemoryTaskStore` hupoteza majukumu seva inapowashwa upya; nakala za uzalishaji zinahitaji
  hifadhi ya pamoja na endelevu yenye ukaguzi wa umiliki.
- **Gharama.** Wakala wa mbali anaweza kufanya miito sifuri, mmoja au kadhaa ya modeli. Usambazaji kwa wengi unaweza kuzidisha matumizi ya tokeni
  ; pendelea kuelekeza kwa **wakala mmoja** anayefaa badala ya kutangaza kwa wengi.

Kwa wakala anayepaswa kuendeshwa baadaye kwa ratiba au tukio badala ya kumwita mshirika mara moja, tazama
[Somo la 10: taratibu](../lesson-10-routines/README.md) (hakikisho).

---

## Mazoezi ya vitendo

1. **Ongeza huduma ya pili.** Nakili `a2a_server.py` ili kufichua wakala wa **employee-search** kwenye port
   9001 ukiwa na Kadi na ujuzi wake. Endesha zote mbili, kisha kiteja kiite kila mmoja.
2. **Ratibu washirika wa mbali.** Jenga `HandoffBuilder` (kiratibu kidogo) ambacho washiriki wake
   wanajumuisha `A2AAgent`s mbili zinazoelekeza kwenye huduma zako mbili. Elekeza swali kwa wakala anayefaa.
3. **Iweke salama.** Ongeza `auth_interceptor` kwa kiteja na utake tokeni ya bearer kwenye seva.
   Nini kitashindwa tokeni ikikosekana? Tokeni itahifadhiwa wapi katika uzalishaji?
4. **Kukabidhi dhidi ya A2A.** Andika aya mbili fupi: ni lini ungeendelea kutumia muundo wa kukabidhi wa ndani ya mchakato wa Somo la 2
   , na ni lini ugumu wa ziada wa A2A unahalalishwa? Toa mfano halisi kwa kila hali.

---

## Rasilimali

- [Kujihudumia mawakala wa A2A — Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/hosting/self-hosting/a2a/)
- [Uwezo wa mtiririko wa kazi na uratibu wa mawakala wengi — Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/workflows/)
- [Maelezo ya itifaki ya A2A](https://a2a-protocol.org/)
- [A2A Python SDK (`a2a-sdk`)](https://github.com/a2aproject/a2a-python)
- [Kuunganisha kwenye mwisho wa A2A kutoka Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent)
- [Muhtasari wa Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Prompt agents katika Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Kutumia mfumo wa Microsoft Copilot pamoja na prompt agents (hakikisho)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Tangazo la mfumo wa Microsoft Copilot na ustahimilivu wa wakala mwenyeji](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Mawakala wanaotumia mfumo wa Microsoft Copilot katika Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Kulinganisha mawakala wa declarative na wa injini maalum kwa Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Ujumuishaji wa Microsoft Agent Framework na Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Kuunganisha kwenye mawakala wa mbali wa A2A kwa Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/a2a)

---

**Iliyotangulia:** [Somo la 6 — Microsoft Toolbox](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Kionyozo**:
Hati hii imetafsiriwa kwa kutumia huduma ya tafsiri ya AI [Co-op Translator](https://github.com/Azure/co-op-translator). Ingawa tunajitahidi kupata usahihi, tafadhali fahamu kwamba tafsiri za kiotomatiki zinaweza kuwa na makosa au upungufu wa usahihi. Hati ya asili katika lugha yake halisi inapaswa kuchukuliwa kama chanzo cha mamlaka. Kwa taarifa muhimu, tafsiri ya kitaalamu inayofanywa na binadamu inapendekezwa. Hatutojibu kwa kuelewa vibaya au tafsiri potofu zinazotokea kutokana na matumizi ya tafsiri hii.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->