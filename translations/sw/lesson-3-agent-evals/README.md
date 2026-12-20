# Somo la 3: Tathmini za Ajenti kwa kutumia Microsoft Foundry

Karibu kwenye somo la tatu la **"Kujenga Ajenti za AI kuanzia Sifuri hadi Uzalishaji"** kozi!

Katika [Somo la 2](../lesson-2-agent-development/README.md) ulijenga ajenti. Katika somo hili
utajifunza jinsi ya kujibu swali gumu zaidi: **je, zinafaa kweli?** Kusafirisha ajenti inayofanya kazi
ni rahisi; kujua ikiwa inaelekeza maombi kwa usahihi, inategemea data yako, na inatumia
zana zake ipasavyo ndiko kunakotofautisha onyesho na mfumo wa uzalishaji.

Katika somo hili tutashughulikia:

- Kwa nini tathmini ya ajenti ni muhimu na inatofautianaje na majaribio ya kawaida
- Tofauti kati ya **uangalizi**, **majaribio ya awali**, na **tathmini**
- Mtiririko wa kazi wa ajenti wengi tutakaopima
- Vitathmini vilivyojengewa ndani vya **Microsoft Foundry** (umuhimu, msingi katika data, usahihi wa miito ya zana, matumizi ya matokeo ya zana)
- Mwongozo wa hatua kwa hatua wa mchakato wa tathmini katika [`agent-evals.py`](../../../lesson-3-agent-evals/agent-evals.py)
- Jinsi ya kuuendesha na kusoma matokeo

---

## Kwa nini kutathmini ajenti?

Jaribio la kawaida la kitengo hukagua kwamba `add(2, 2) == 4`. Ajenti hawafanyi kazi hivyo — kidokezo kilekile
kinaweza kutoa maneno tofauti kila kinapoendeshwa, zana zinaweza kuitwa kwa mpangilio tofauti, na
"usahihi" mara nyingi huwa wa viwango tofauti badala ya jibu la ndiyo au hapana. Huwezi kukagua mifuatano halisi ya maandishi.

Badala yake, unatathmini ajenti kwa kutumia **vipimo vya ubora** vinavyotumia *vitathmini vinavyotegemea modeli* (pia
vinavyoitwa "LLM kama mwamuzi") pamoja na ukaguzi usiobadilika wa matumizi ya zana. Hii hukufahamisha mambo kama:

- Je, jibu lilijibu swali kwa hakika? (**umuhimu**)
- Je, jibu linaungwa mkono na data iliyopatikana, au ajenti ilibuni taarifa? (**msingi katika data**)
- Je, ajenti iliita zana sahihi kwa hoja sahihi? (**usahihi wa miito ya zana**)
- Je, ajenti ilitumia kwa hakika kile kilichorejeshwa na zana? (**matumizi ya matokeo ya zana**)

### Tabaka tatu zinazokamilishana za ubora

Hizi si mbinu zinazoshindana — ajenti ya uzalishaji hutumia zote tatu:

| Tabaka | Swali linalojibiwa | Gharama | Wakati wa kuendesha | Limeangaziwa katika |
|-------|--------------------|------|--------------|------------|
| **Uangalizi / ufuatiliaji** | *Ajenti ilifanya nini, hatua kwa hatua?* | Uingizaji na uhifadhi wa data za telemetry vinaweza kutozwa | Mara kwa mara katika mazingira ya uzalishaji, baada ya kusanidiwa | Somo hili |
| **Majaribio ya awali** | *Je, ajenti inapatikana na inafuata kidokezo chake cha msingi?* | Simu moja au zaidi za modeli ya moja kwa moja | Kwa mikono baada ya kusambaza katika kozi hii | [Somo la 4](../lesson-4-agentdeployment/README.md#smoke-testing-the-hosted-agent-ci-gate) |
| **Tathmini** | *Je, majibu ni **bora** kwa kiwango gani?* | Huchukua muda zaidi, gharama hutegemea matumizi ya modeli | Inapohitajika / kila usiku / kabla ya kutolewa | Somo hili |

Majaribio ya awali hujibu "je, imeharibika?"; tathmini hujibu "je, ni nzuri?". Unahitaji yote mawili.

---

## Mahitaji ya awali

1. Kamilisha [Somo la 2](../lesson-2-agent-development/README.md) (ajenti + hifadhi ya vekta).
2. Mradi wa **Microsoft Foundry** wenye jukumu la **Mtumiaji wa Foundry** na usambazaji wa mazungumzo kwa ajili ya mwamuzi. Angalia [mahitaji ya awali ya tathmini ya wingu](https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/cloud-evaluation#prerequisites).
3. **Azure CLI** ukiwa umeingia: `az login`.
4. **Python 3.12+** na mazingira pepe ya Somo la 2 yakiwa yamewashwa. Kutoka kwenye mzizi wa hazina:

   ```bash
   python -m pip install -r requirements.txt
   ```

5. Tumia tena mipangilio ya mzizi wa hazina yako `.env`:

   | Kigezo | Kusudi |
   |----------|---------|
   | `FOUNDRY_PROJECT_ENDPOINT` | Mwisho wa mradi wako wa Foundry (`https://<account>.services.ai.azure.com/api/projects/<project>`). Husomwa na `FoundryChatClient` **na** msaidizi wa tathmini wa ajenti. |
   | `FOUNDRY_MODEL` | Usambazaji wa modeli ambao **ajenti** hutumia (kwa mfano, `gpt-5.1`). |
   | `FOUNDRY_CODING_MODEL` | Usambazaji wa maombi ya usimbaji (huwa chaguo-msingi la `gpt-5-codex`). |
   | `VECTOR_STORE_ID` | Hifadhi ya vekta ya saraka ya wafanyakazi iliyoundwa katika Somo la 2 |
   | `AZURE_AI_MODEL_DEPLOYMENT_NAME` | Usambazaji wa modeli unaotumiwa **na vitathmini** (huwa chaguo-msingi la `FOUNDRY_MODEL`, kisha `gpt-5.1`) |

> Vitathmini vyenyewe vinaendeshwa na modeli, kwa hiyo `AZURE_AI_MODEL_DEPLOYMENT_NAME`
> hudhibiti usambazaji unaofanya tathmini — si lazima uwe modeli ileile ambayo
> ajenti zako hutumia.

---

## Mtiririko wa kazi tunaoutathmini

Ili kutathmini kitu, kwanza unahitaji kukiendesha. Somo hili linatumia tena mtiririko wa kazi wa **Kumwanzisha Msanidi**
wa ajenti wengi: mratibu wa **upangaji wa awali** hukabidhi kazi kwa wataalamu watatu.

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

Mtiririko wa kazi umejengwa kwa **makabidhiano** ya uratibu wa Microsoft Agent Framework. Wazo kuu
la tathmini ni kwamba **kila zamu ya ajenti huhifadhiwa upande wa seva** na kutambuliwa kwa
`response_id`. Vitambulisho hivyo ndivyo tunavyowasilisha kwa huduma ya tathmini.

---

## Mchakato wa tathmini, hatua kwa hatua

[`agent-evals.py`](../../../lesson-3-agent-evals/agent-evals.py) hutekeleza mchakato wa hatua sita. Hivi ndivyo kila hatua hufanya
na kwa nini.

### Hatua ya 1 — Endesha mtiririko wa kazi na ufuatilie vitambulisho vya majibu

Mfano hupitisha `store=True` katika chaguo-msingi za kila ajenti na huendesha `workflow.run(query, stream=True)`. Kwa kila ajenti, hurekodi kila `AgentResponseUpdate.response_id`ya kipekee. Kitambulisho cha jibu hutambua jibu moja la modeli lililohifadhiwa, si mazungumzo yote. Majibu yaliyohifadhiwa ndiyo
malighafi ya tathmini — unatathmini majibu *halisi* yanayofanana na ya uzalishaji, si majibu
yaliyotengenezwa upya.

### Hatua ya 2 — Fupisha kilichonaswa

Muhtasari wa haraka huchapisha idadi ya majibu yaliyotolewa na kila ajenti, ili uweze kuthibitisha kuwa mtiririko wa kazi
ulitumia kwa hakika ajenti unaokusudia kutathmini.

### Hatua ya 3 — Pata majibu ya mwisho

Kwa kila ajenti, `response_id` ya mwisho hupatikana kupitia
mteja wa OpenAI unaooana na mradi (`project_client.get_openai_client().responses.retrieve(...)`) ili uweze kuhakiki
maandishi yatakayotathminiwa.

### Hatua ya 4 — Unda tathmini

Tathmini huundwa kwa kutumia vitathmini vinne **vilivyojengewa ndani vya Foundry**:

| Kitathmini | `evaluator_name` | Kinachopimwa |
|-----------|------------------|------------------|
| Umuhimu | `builtin.relevance` | Je, jibu linashughulikia ombi la mtumiaji? |
| Msingi katika data | `builtin.groundedness` | Je, jibu linaungwa mkono na data iliyopatikana kutoka kwa/zana (na si kubuniwa?)? |
| Usahihi wa miito ya zana | `builtin.tool_call_accuracy` | Je, zana sahihi ziliitwa kwa hoja sahihi? |
| Matumizi ya matokeo ya zana | `builtin.tool_output_utilization` | Je, ajenti ilitumia kwa hakika matokeo ya zana katika jibu lake? |

Kila kitathmini huanzishwa kwa usambazaji uliotajwa na `AZURE_AI_MODEL_DEPLOYMENT_NAME`.

> **Kwa nini hivi vinne?** Umuhimu na msingi katika data hupima *ubora wa jibu*; vitathmini viwili vya zana
> hupima *tabia ya kiwakala* — sehemu ambayo vipimo vya kawaida vya NLP hukosa kabisa. Kwa mfumo
> unaotumia zana na ajenti wengi, vipimo vya zana mara nyingi hufichua matatizo halisi.

### Hatua ya 5 — Endesha tathmini

Majibu `response_id`yaliyorekodiwa hupitishwa kwa `evals.runs.create(...)` kama chanzo cha data. Huduma
huendesha tena kila jibu lililohifadhiwa kupitia kila kitathmini.

### Hatua ya 6 — Fuatilia na usome matokeo

Baada ya kukamilika, mfano huchapisha idadi ya matokeo na
**`report_url`** — kiungo cha moja kwa moja cha kufungua Foundry portal, ambapo unaweza kukagua alama za kila kipimo,
idadi ya zilizofaulu/na zilizofeli, pamoja na majibu yaliyotathminiwa moja moja. Uendeshaji ukifeli au ukighairiwa, hitilafu huripotiwa. Mfano huacha kusubiri baada ya dakika 15; jambo hili **halifanyi** uendeshaji wa wingu ugairi. Tumia kitambulisho chake kilichochapishwa kukagua portal.

---

## Iendeshe

```bash
python lesson-3-agent-evals/agent-evals.py
```

Kwa chaguo-msingi, hutathmini swali la kwanza la mfano
(`"I'm new here! Has anyone worked at Microsoft here?"`). Maswali mengine mawili ya mfano ya kujifunza na usimbaji
yamejumuishwa katika `run_evaluation_workflow()` — badilisha kigezo cha `query` ili kujaribu hali za uelekezaji
zinazotumia ajenti wengi zaidi katika uendeshaji mmoja.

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

Tathmini hukuambia *majibu yalikuwa mazuri kwa kiwango gani* ; **uangalizi** hukuambia *kilichotokea*
ili kuyatoa. Hati ya tathmini hutumia vitambulisho vya majibu yaliyohifadhiwa na haiwashi ufuatiliaji wala kuhitaji rasilimali ya Application Insights. Ili kuuwasha, unganisha Application Insights kwenye mradi, sakinisha kisafirishaji cha hiari katika mazingira yako pepe, kisha uiwashe mara moja katika `create_agents`, mara tu baada ya kuunda `triage_client`:

```bash
python -m pip install "azure-monitor-opentelemetry>=1.8.10,<2"
```

```python
await triage_client.configure_azure_monitor(enable_sensitive_data=False)
```

Tumia ufuatiliaji kuchunguza alama mbaya: kwa mfano, je, ajenti wa wafanyakazi aliita utafutaji wa faili? Zima kurekodi maudhui nyeti unapotumia data halisi ya wafanyakazi. Uingizaji na uhifadhi wa data za telemetry vinaweza kutozwa.

---

## Kutoka kwenye "inaendesha" hadi "nzuri": jinsi ya kutumia hili kwa vitendo

- **Kizuizi kabla ya kutolewa.** Endesha tathmini kwa seti isiyobadilika ya maswali wakilishi kabla ya
  kupeleka kidokezo au modeli mpya. Linganisha alama na toleo lililotangulia — chukulia kushuka kwa alama kama
  kurudi nyuma kwa ubora.
- **Kiashiria cha ubora cha kila usiku.** Panga tathmini ili kugundua mabadiliko yanayotokana na data au utegemezi
  uliobadilika.
- **Iunganishe na majaribio ya awali.** Endesha [jaribio la awali la Somo la 4](../lesson-4-agentdeployment/README.md#smoke-testing-the-hosted-agent-ci-gate)
  kwenye mwisho uliosambazwa. Tumia tathmini kwa ratiba au kabla ya kutolewa kwa ukaguzi wa kina zaidi wa ubora; katika kozi hii, ukaguzi wa moja kwa moja haufanyiki kiotomatiki kila muunganisho unapofanywa.

---

## Dokezo kuhusu uoanifu wa SDK

Mfano hutumia mteja wa OpenAI wa mradi na [mkataba wa tathmini ya majibu yaliyohifadhiwa](https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/cloud-evaluation-deployed-interactions). Tumia utegemezi uliowekwa maalum kwa kozi unapofuata mwongozo huu. Ikiwa kipimo mahususi cha zana hakina alama, angalia ikiwa jibu hilo lilikuwa na mwito wa zana au matokeo yake; jibu linalokabidhi kazi pekee si jibu kamili.

Maktaba ya mteja wa OpenAI inaweza kuonyesha onyo la kuacha kutumia API ya Evals ya OpenAI. Mfano huu hupiga **mwisho wa mradi wako wa Foundry**, wala si `api.openai.com`; tumia mwongozo wa Microsoft Foundry hapo juu kwa mkataba wa huduma ya Azure.

---

## Hatua zinazofuata

Tathmini haikomi baada ya uzinduzi. [Somo la 12](../lesson-12-production-monitoring/README.md) hutathmini trafiki ya moja kwa moja kwa kutumia tathmini endelevu, [Somo la 9](../lesson-9-agent-optimizer/README.md) hutumia seti ya data ya tathmini kuboresha ajenti kiotomatiki (ya majaribio), na [Somo la 13](../lesson-13-agent-cicd/README.md) hubadilisha tathmini na majaribio ya awali kuwa vizuizi vya maombi ya kuvuta mabadiliko.

---

## Rasilimali

- [Tathmini modeli na programu za AI zalishi (Microsoft Learn)](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/evaluation-approach-gen-ai)
- [Vitathmini vilivyojengewa ndani vya AI zalishi](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/evaluation-evaluators/agent-evaluators)
- [Uangalizi katika Microsoft Foundry](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/observability)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [Uratibu wa makabidhiano ya ajenti](https://learn.microsoft.com/en-us/agent-framework/workflows/orchestrations/handoff)
- [Muhtasari wa Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Ajenti za vidokezo katika Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Tumia Microsoft Copilot harness pamoja na ajenti za vidokezo (ya majaribio)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Tangazo la Microsoft Copilot harness na ustahimilivu wa ajenti zinazopangishwa](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Ajenti zinazoendeshwa na Microsoft Copilot harness katika Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Linganisha ajenti za injini tangazo na za injini maalum za Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Muunganisho wa Microsoft Agent Framework na Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Muhtasari wa ufuatiliaji wa ajenti na mambo ya kuzingatia kuhusu gharama](https://learn.microsoft.com/en-us/azure/foundry/observability/concepts/trace-agent-concept)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Kionyozo**:
Hati hii imetafsiriwa kwa kutumia huduma ya tafsiri ya AI [Co-op Translator](https://github.com/Azure/co-op-translator). Ingawa tunajitahidi kupata usahihi, tafadhali fahamu kwamba tafsiri za kiotomatiki zinaweza kuwa na makosa au upungufu wa usahihi. Hati ya asili katika lugha yake halisi inapaswa kuchukuliwa kama chanzo cha mamlaka. Kwa taarifa muhimu, tafsiri ya kitaalamu inayofanywa na binadamu inapendekezwa. Hatutojibu kwa kuelewa vibaya au tafsiri potofu zinazotokea kutokana na matumizi ya tafsiri hii.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->