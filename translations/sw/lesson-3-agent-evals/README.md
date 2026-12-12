# Somo la 3: Tathmini za Mawakala kwa kutumia Microsoft Foundry

Karibu kwenye somo la tatu la **"Kujenga Mawakala wa AI kuanzia Sifuri hadi Uzalishaji"** kozi!

Katika [Somo la 2](../lesson-2-agent-development/README.md) ulijenga mawakala. Katika somo hili
utajifunza jinsi ya kujibu swali gumu zaidi: **je, wanafanya kazi vizuri?** Kusafirisha wakala
unaofanya kazi ni rahisi; kujua kama unaelekeza maombi ipasavyo, unategemea data yako, na unatumia
zana zake vizuri ndiko kunakotofautisha onyesho na mfumo wa uzalishaji.

Katika somo hili tutashughulikia:

- Kwa nini tathmini ya mawakala ni muhimu na inavyotofautiana na majaribio ya kawaida
- Tofauti kati ya **uangalizi**, **majaribio ya awali**, na **tathmini**
- Mtiririko wa kazi wa mawakala wengi tutakaoupima
- Vikadiriaji vilivyojengewa ndani vya **Microsoft Foundry** (umuhimu, uthibitishwaji, usahihi wa kuita zana, matumizi ya matokeo ya zana)
- Mwongozo wa hatua kwa hatua wa mchakato wa tathmini katika [`agent-evals.py`](../../../lesson-3-agent-evals/agent-evals.py)
- Jinsi ya kuuendesha na kusoma matokeo

---

## Kwa nini utathmini mawakala?

Jaribio la kawaida la kitengo huthibitisha kwamba `add(2, 2) == 4`. Mawakala hawafanyi kazi hivyo — kidokezo kilekile
kinaweza kutoa maneno tofauti kila kinapoendeshwa, zana zinaweza kuitwa kwa mpangilio tofauti, na
mara nyingi “usahihi” huwa wa viwango tofauti badala ya kuwa ndiyo au hapana. Huwezi kuthibitisha kwa kulinganisha tungo halisi.

Badala yake, unatathmini mawakala kwa kuzingatia **vipimo vya ubora** ukitumia *vikadiriaji vinavyotegemea modeli* (ambavyo pia
huitwa “LLM-as-a-judge”) pamoja na ukaguzi bainifu wa matumizi ya zana. Hii hukuambia mambo kama:

- Je, jibu lilijibu swali kweli? (**umuhimu**)
- Je, jibu linaungwa mkono na data iliyopatikana, au wakala alibuni taarifa? (**uthibitishwaji**)
- Je, wakala aliita zana sahihi kwa hoja sahihi? (**usahihi wa kuita zana**)
- Je, wakala alitumia kweli kile kilichorejeshwa na zana? (**matumizi ya matokeo ya zana**)

### Tabaka tatu za ubora zinazokamilishana

Hizi si mbinu zinazoshindana — wakala wa uzalishaji huzitumia zote tatu:

| Tabaka | Swali linalojibiwa | Gharama | Wakati wa kuendesha | Limeangaziwa katika |
|-------|--------------------|------|--------------|------------|
| **Uangalizi / ufuatiliaji** | *Wakala alifanya nini, hatua kwa hatua?* | Uingizaji na uhifadhi wa data ya telemetry unaweza kutozwa | Mara kwa mara katika uzalishaji, baada ya kusanidi | Somo hili |
| **Majaribio ya awali** | *Je, wakala anapatikana na anafuata kidokezo chake cha msingi?* | Simu moja au zaidi za modeli halisi | Kwa mikono baada ya kutumwa katika kozi hii | [Somo la 4](../lesson-4-agentdeployment/README.md#smoke-testing-the-hosted-agent-ci-gate) |
| **Tathmini** | *Majibu ni **mazuri** kwa kiwango gani?* | Huchukua muda zaidi, gharama huhesabiwa kwa matumizi ya modeli | Inapohitajika / kila usiku / kabla ya kutolewa | Somo hili |

Majaribio ya awali hujibu “je, imeharibika?”; tathmini hujibu “je, ni nzuri?”. Unahitaji yote mawili.

---

## Mahitaji ya awali

1. Umemaliza [Somo la 2](../lesson-2-agent-development/README.md) (mawakala + hifadhi ya vekta).
2. Mradi wa **Microsoft Foundry** wenye jukumu la **Foundry User** na utumaji wa chat kwa ajili ya hakimu. Angalia [mahitaji ya awali ya tathmini ya wingu](https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/cloud-evaluation#prerequisites).
3. **Azure CLI** ikiwa imeidhinishwa: `az login`.
4. **Python 3.12+** na mazingira pepe ya Somo la 2 yamewashwa. Kutoka kwenye mzizi wa hazina:

   ```bash
   python -m pip install -r requirements.txt
   ```

5. Tumia tena vigezo vilivyo kwenye mzizi wa hazina yako `.env`:

   | Kigezo | Madhumuni |
   |----------|---------|
   | `FOUNDRY_PROJECT_ENDPOINT` | Mwisho wa mradi wako wa Foundry (`https://<account>.services.ai.azure.com/api/projects/<project>`). Husomwa na mawakala' `FoundryChatClient` **na** msaidizi wa tathmini. |
   | `FOUNDRY_MODEL` | Utumaji wa modeli ambao **mawakala** hutumia (kwa mfano, `gpt-5.1`). |
   | `FOUNDRY_CODING_MODEL` | Utumaji kwa maombi ya kuandika msimbo (ni chaguo-msingi la `gpt-5-codex`). |
   | `VECTOR_STORE_ID` | Hifadhi ya vekta ya saraka ya wafanyakazi iliyoundwa katika Somo la 2 |
   | `AZURE_AI_MODEL_DEPLOYMENT_NAME` | Utumaji wa modeli unaotumiwa **na vikadiriaji** (ni chaguo-msingi la `FOUNDRY_MODEL`, kisha `gpt-5.1`) |

> Vikadiriaji vyenyewe huendeshwa na modeli, kwa hiyo `AZURE_AI_MODEL_DEPLOYMENT_NAME`
> hudhibiti utumaji utakaofanya tathmini — si lazima uwe modeli ileile ambayo
> mawakala wako hutumia.

---

## Mtiririko wa kazi tunaoutathmini

Ili kutathmini kitu, lazima kwanza ukiendeshe. Somo hili linatumia tena mtiririko wa kazi wa **Developer Onboarding**
wa mawakala wengi: mratibu wa **triage** hukabidhi kazi kwa wataalamu watatu.

```mermaid
flowchart TD
    User([New developer]) --> Triage[Triage Agent<br/>coordinator]
    Triage -->|org / people questions| Employee[Employee Search Agent<br/>file-search tool]
    Triage -->|training / learning| Learning[Learning Agent<br/>Microsoft Learn MCP]
    Triage -->|coding help| Learning
    Learning -->|hands off with context| Coding[Coding Agent<br/>code generation]
    Employee -. captured responses .-> Evals[(Foundry<br/>Evaluations)]
    Learning -. captured responses .-> Evals
    Coding -. captured responses .-> Evals
    Triage -. captured responses .-> Evals
```

Mtiririko wa kazi umejengwa kwa **handoff** ya upangaji wa Microsoft Agent Framework. Jambo kuu
la tathmini ni kwamba **kila zamu ya wakala huhifadhiwa upande wa seva** na kutambuliwa kwa
`response_id`. Hizi ndizo ID tunazokabidhi kwa huduma ya tathmini.

---

## Mchakato wa tathmini, hatua kwa hatua

[`agent-evals.py`](../../../lesson-3-agent-evals/agent-evals.py) hutumia mchakato wa hatua sita. Hivi ndivyo kila hatua inavyofanya
na kwa nini.

### Hatua ya 1 — Endesha mtiririko wa kazi na ufuatilie ID za majibu

Sampuli hupitisha `store=True` katika chaguo-msingi za kila wakala na kuendesha `workflow.run(query, stream=True)`. Kwa kila wakala, huhifadhi kila `AgentResponseUpdate.response_id`tofauti. ID ya jibu hutambua jibu moja la modeli lililohifadhiwa, si mazungumzo yote. Majibu yaliyohifadhiwa ndiyo
malighafi ya tathmini — unatathmini majibu halisi ya *uzalishaji* , si majibu yaliyotolewa upya
.

### Hatua ya 2 — Fanya muhtasari wa kilichokusanywa

Muhtasari mfupi huchapisha idadi ya majibu yaliyotolewa na kila wakala, ili uweze kuthibitisha kuwa mtiririko wa kazi
uliendesha kweli mawakala unaokusudia kuwatathmini.

### Hatua ya 3 — Pata majibu ya mwisho

Kwa kila wakala, jibu la mwisho la `response_id` hupatikana kupitia mteja wa OpenAI unaooana na
mradi (`project_client.get_openai_client().responses.retrieve(...)`) ili uweze kuhakiki
maandishi yatakayotathminiwa.

### Hatua ya 4 — Unda tathmini

Tathmini huundwa kwa kutumia vikadiriaji vinne vya Foundry **vilivyojengewa ndani**:

| Kikadiriaji | `evaluator_name` | Kinachopima |
|-----------|------------------|------------------|
| Umuhimu | `builtin.relevance` | Je, jibu linashughulikia ombi la mtumiaji? |
| Uthibitishwaji | `builtin.groundedness` | Je, jibu linaungwa mkono na data iliyopatikana kutoka/kwenye zana (badala ya kubuniwa?)? |
| Usahihi wa kuita zana | `builtin.tool_call_accuracy` | Je, zana sahihi ziliitwa kwa hoja sahihi? |
| Matumizi ya matokeo ya zana | `builtin.tool_output_utilization` | Je, wakala alitumia kweli matokeo ya zana katika jibu lake? |

Kila kikadiriaji huanzishwa kwa utumaji uliotajwa na `AZURE_AI_MODEL_DEPLOYMENT_NAME`.

> **Kwa nini hivi vinne?** Umuhimu na uthibitishwaji hupima *ubora wa jibu*; vikadiriaji viwili vya zana
> hupima *tabia ya kiwakala* — sehemu ambayo vipimo vya kawaida vya NLP hukosa kabisa. Kwa mfumo unaotumia zana na mawakala wengi,
> vipimo vya zana mara nyingi ndivyo hufichua matatizo halisi ya utendaji.

### Hatua ya 5 — Endesha tathmini

Majibu yaliyokusanywa `response_id`hupitishwa kwa `evals.runs.create(...)` kama chanzo cha data. Huduma
hupitisha tena kila jibu lililohifadhiwa kwenye kila kikadiriaji.

### Hatua ya 6 — Fuatilia na usome matokeo

Tathmini inapokamilika, sampuli huchapisha idadi ya matokeo na
**`report_url`** — kiungo cha moja kwa moja kwenye lango la Foundry ambapo unaweza kukagua alama za kila kipimo,
idadi ya/mafaulu na kushindwa, pamoja na majibu binafsi yaliyotathminiwa. Uendeshaji ulioshindwa au ulioghairiwa husababisha hitilafu. Sampuli huacha kusubiri baada ya dakika 15; hii **ha** ighairi uendeshaji wa wingu. Tumia ID iliyochapishwa kuangalia lango.

---

## Iendeshe

```bash
python lesson-3-agent-evals/agent-evals.py
```

Kwa chaguo-msingi, hutathmini swali la kwanza la mfano
(`"I'm new here! Has anyone worked at Microsoft here?"`). Maswali mengine mawili ya mfano ya kujifunza na kuandika msimbo
yamo kwenye `run_evaluation_workflow()` — badilisha kigezo cha `query` ili kujaribu hali za uelekezaji
zinazoendesha mawakala wengi zaidi katika uendeshaji mmoja.

Mtiririko unaotarajiwa kwenye dashibodi:

```
Step 1: Running Developer Onboarding Workflow
Step 2: Response Data Summary
Step 3: Fetching Agent Responses
Step 4: Creating Evaluation
Step 5: Running Evaluation
Step 6: Monitoring Evaluation
  Status: running ...
  Evaluation completed successfully
  Report URL: https://...   <-- open this in the Foundry portal
```

---

## Uangalizi na ufuatiliaji

Tathmini hukuambia *majibu yalikuwa mazuri kwa kiwango gani* ; **uangalizi** hukueleza *kilichotokea*
ili kuyatoa. Hati ya tathmini hutumia ID za majibu yaliyohifadhiwa na haiwashi ufuatiliaji wala kuhitaji rasilimali ya Application Insights. Ili kujiunga, unganisha Application Insights kwenye mradi, sakinisha kisafirishaji cha hiari kwenye mazingira yako pepe, kisha ukiwashe mara moja katika `create_agents`, mara tu baada ya kuunda `triage_client`:

```bash
python -m pip install "azure-monitor-opentelemetry>=1.8.10,<2"
```

```python
await triage_client.configure_azure_monitor(enable_sensitive_data=False)
```

Tumia ufuatiliaji kuchunguza alama mbaya: kwa mfano, je, wakala wa wafanyakazi aliita utafutaji wa faili? Usirekodi maudhui nyeti unaposhughulikia data halisi ya wafanyakazi. Uingizaji na uhifadhi wa data ya telemetry unaweza kutozwa.

---

## Kutoka “inaendeshwa” hadi “nzuri”: jinsi ya kutumia hili kwa vitendo

- **Kizuizi kabla ya kutolewa.** Endesha tathmini kwa kutumia seti isiyobadilika ya maswali wakilishi kabla ya
  kupeleka kidokezo au modeli mpya. Linganisha alama na toleo lililotangulia — chukulia kushuka kuwa
  kurudi nyuma kwa ubora.
- **Kiashiria cha ubora cha kila usiku.** Panga tathmini ili kugundua kuyumba kunakosababishwa na mabadiliko ya data au vitegemezi
  .
- **Oanisha na majaribio ya awali.** Endesha [jaribio la awali la Somo la 4](../lesson-4-agentdeployment/README.md#smoke-testing-the-hosted-agent-ci-gate)
  kwenye sehemu ya mwisho iliyotumwa. Tumia tathmini kwa ratiba au kabla ya kutolewa ili kufanya ukaguzi wa kina wa ubora; katika kozi hii, ukaguzi wowote wa moja kwa moja hauendeshwi kiotomatiki kwa kila muunganisho wa mabadiliko.

---

## Dokezo kuhusu ulinganifu wa SDK

Sampuli hutumia mteja wa OpenAI wa kiwango cha mradi na mkataba wa tathmini ya majibu [yaliyohifadhiwa](https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/cloud-evaluation-deployed-interactions). Unapofuata mwongozo huu, tumia vitegemezi vilivyobandikwa vya kozi. Ikiwa kipimo maalum cha zana hakina alama, angalia kama jibu hilo lilikuwa na wito wa zana au matokeo yake; jibu linalokabidhi kazi pekee si jibu kamili.

Maktaba ya mteja wa OpenAI inaweza kuonyesha onyo la kuacha kutumia API ya Evals ya OpenAI. Sampuli hii huita **mwisho wa mradi wako wa Foundry**, si `api.openai.com`; tumia mwongozo wa Microsoft Foundry hapo juu kuhusu mkataba wa huduma ya Azure.

---

## Hatua inayofuata

Tathmini haikomi baada ya uzinduzi. [Somo la 12](../lesson-12-production-monitoring/README.md) hutathmini trafiki ya moja kwa moja kwa kutumia tathmini endelevu, [Somo la 9](../lesson-9-agent-optimizer/README.md) hutumia seti ya data ya tathmini kuboresha wakala kiotomatiki (katika toleo la hakikisho), na [Somo la 13](../lesson-13-agent-cicd/README.md) hubadilisha tathmini na majaribio ya awali kuwa vizuizi vya ombi la kuunganisha mabadiliko.

---

## Nyenzo

- [Tathmini modeli na programu za AI zalishi (Microsoft Learn)](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/evaluation-approach-gen-ai)
- [Vikadiriaji vilivyojengewa ndani vya AI zalishi](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/evaluation-evaluators/agent-evaluators)
- [Uangalizi katika Microsoft Foundry](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/observability)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [Upangaji wa handoff wa wakala](https://learn.microsoft.com/en-us/agent-framework/workflows/orchestrations/handoff)
- [Muhtasari wa Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Mawakala wa kidokezo katika Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Tumia Microsoft Copilot harness pamoja na mawakala wa kidokezo (hakikisho)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Tangazo la Microsoft Copilot harness na ustahimilivu wa mawakala waliopangishwa](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Mawakala wanaotumia Microsoft Copilot harness katika Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Linganisha mawakala wa injini elekezi na injini maalum kwa Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Muunganisho wa Microsoft Agent Framework na Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Muhtasari wa ufuatiliaji wa wakala na mambo ya kuzingatia kuhusu gharama](https://learn.microsoft.com/en-us/azure/foundry/observability/concepts/trace-agent-concept)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Kionyozo**:
Hati hii imetafsiriwa kwa kutumia huduma ya tafsiri ya AI [Co-op Translator](https://github.com/Azure/co-op-translator). Ingawa tunajitahidi kupata usahihi, tafadhali fahamu kwamba tafsiri za kiotomatiki zinaweza kuwa na makosa au upungufu wa usahihi. Hati ya asili katika lugha yake halisi inapaswa kuchukuliwa kama chanzo cha mamlaka. Kwa taarifa muhimu, tafsiri ya kitaalamu inayofanywa na binadamu inapendekezwa. Hatutojibu kwa kuelewa vibaya au tafsiri potofu zinazotokea kutokana na matumizi ya tafsiri hii.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->