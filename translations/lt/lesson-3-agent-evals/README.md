# 3 pamoka: agentų vertinimas naudojant „Microsoft Foundry“

Sveiki atvykę į trečiąją kurso **"Dirbtinio intelekto agentų kūrimas nuo nulio iki gamybos"** pamoką!

Per [2 pamoką](../lesson-2-agent-development/README.md) sukūrėte agentus. Šioje pamokoje
sužinosite, kaip atsakyti į kur kas sudėtingesnį klausimą: **ar jie veikia gerai?** Sukurti veikiantį agentą
nesunku; žinoti, ar jis tinkamai parenka maršrutą, remiasi jūsų duomenimis ir tinkamai naudoja savo
įrankius – tai skiria demonstracinę versiją nuo gamybinės sistemos.

Šioje pamokoje aptarsime:

- kodėl svarbu vertinti agentus ir kuo tai skiriasi nuo įprasto testavimo
- skirtumą tarp **stebimumo**, **greitųjų testų**, ir **vertinimų**
- daugelio agentų darbo eigą, kurią matuosime
- „Microsoft Foundry“ įtaisytuosius **vertinimo įrankius** (aktualumą, pagrįstumą, įrankio iškvietimo tikslumą ir įrankio išvesties panaudojimą)
- nuoseklią vertinimo grandinės apžvalgą, pateikiamą [`agent-evals.py`](../../../lesson-3-agent-evals/agent-evals.py)
- kaip ją paleisti ir interpretuoti rezultatus

---

## Kodėl vertinti agentus?

Įprastas vienetinis testas tikrina, ar `add(2, 2) == 4`gaunama tai, ko tikimasi. Agentai taip neveikia – tas pats
raginys kiekvieną kartą gali pateikti kitaip suformuluotą atsakymą, įrankiai gali būti iškviečiami skirtinga tvarka, o
„teisingumas“ dažnai yra laipsniškas, o ne dvejetainis dalykas. Negalite tikrinti tikslių eilučių.

Vietoj to agentus vertinate pagal **kokybės aspektus** naudodami modeliais pagrįstus *vertinimo įrankius* (dar
vadinamus „LLM-as-a-judge“) ir deterministines įrankių naudojimo patikras. Taip sužinote, pavyzdžiui:

- Ar atsakymas iš tikrųjų atitiko klausimą? (**aktualumas**)
- Ar atsakymą pagrindžia gauti duomenys, ar agentas haliucinavo? (**pagrįstumas**)
- Ar agentas iškvietė tinkamą įrankį su tinkamais argumentais? (**įrankio iškvietimo tikslumas**)
- Ar agentas iš tikrųjų panaudojo tai, ką grąžino įrankis? (**įrankio išvesties panaudojimas**)

### Trys vienas kitą papildantys kokybės sluoksniai

Tai ne konkuruojantys metodai – gamybinis agentas naudoja visus tris:

| Sluoksnis | Į kokį klausimą atsako | Kaina | Kada vykdomas | Aptariama |
|-------|--------------------|------|--------------|------------|
| **Stebimumas / ir sekimas** | *Ką agentas darė, žingsnis po žingsnio?* | Telemetrijos priėmimas ir saugojimas gali kainuoti | Nuolat, gamybinėje aplinkoje, atlikus konfigūraciją | Šioje pamokoje |
| **Greitieji testai** | *Ar agentas pasiekiamas ir laikosi pagrindinio raginimo?* | Vienas ar daugiau realių modelio iškvietimų | Šiame kurse – rankiniu būdu, įdiegus | [4 pamoka](../lesson-4-agentdeployment/README.md#smoke-testing-the-hosted-agent-ci-gate) |
| **Vertinimai** | *Ar **geri** yra atsakymai?* | Lėtesni, apmokestinami pagal modelio naudojimą | Pagal poreikį / naktimis / prieš išleidimą | Šioje pamokoje |

Greitieji testai atsako į klausimą „ar sugedo?“, o vertinimai – „ar gerai veikia?“. Reikia abiejų.

---

## Būtinosios sąlygos

1. Užbaikite [2 pamoką](../lesson-2-agent-development/README.md) (ir sukurkite agentus bei vektorių saugyklą).
2. „Microsoft Foundry“ **projektas** su „Foundry User“ **vaidmeniu** ir pokalbių modelio diegimu, kuris bus naudojamas kaip vertintojas. Peržiūrėkite [vertinimo debesyje būtinas sąlygas](https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/cloud-evaluation#prerequisites).
3. **„Azure CLI“** turi būti autentifikuota: `az login`.
4. **Python 3.12+** ir aktyvinta 2 pamokos virtualioji aplinka. Iš saugyklos šakninio katalogo:

   ```bash
   python -m pip install -r requirements.txt
   ```

5. Pakartotinai naudokite saugyklos šakninio katalogo `.env`:

   | Kintamasis | Paskirtis |
   |----------|---------|
   | `FOUNDRY_PROJECT_ENDPOINT` | „Foundry“ projekto galinis punktas (`https://<account>.services.ai.azure.com/api/projects/<project>`). Jį skaito agentų `FoundryChatClient` **ir** vertinimo pagalbinė priemonė. |
   | `FOUNDRY_MODEL` | Modelio diegimas, kuriame veikia **agentai** (numatytoji reikšmė – (pvz. `gpt-5.1`). |
   | `FOUNDRY_CODING_MODEL` | Diegimas kodo užklausoms (Numatytoji reikšmė yra `gpt-5-codex`). |
   | `VECTOR_STORE_ID` | 2 pamokoje sukurta darbuotojų katalogo vektorių saugykla |
   | `AZURE_AI_MODEL_DEPLOYMENT_NAME` | Vertintojų naudojamas modelio diegimas **naudojamas** (Numatytoji reikšmė yra `FOUNDRY_MODEL`, tada `gpt-5.1`) |

> Patys vertinimo įrankiai veikia naudodami modelį, todėl `AZURE_AI_MODEL_DEPLOYMENT_NAME`
> nustato, kuris diegimas atlieka vertinimą – tai nebūtinai turi būti tas pats modelis, kurį naudoja jūsų
> agentai.

---

## Vertinama darbo eiga

Norėdami ką nors įvertinti, pirmiausia turite tai paleisti. Šioje pamokoje vėl naudojama **Developer Onboarding**
daugelio agentų darbo eiga: **užklausų paskirstymo** koordinatorius perduoda užduotis trims specialistams.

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

Darbo eiga sukurta naudojant „Microsoft Agent Framework“ **perdavimo** orkestravimą. Pagrindinė
vertinimo **idėja ta, kad kiekvieno agento ėjimas išsaugomas serverio pusėje** ir identifikuojamas pagal
`response_id`ID. Šiuos ID perduodame vertinimo tarnybai.

---

## Vertinimo grandinė, žingsnis po žingsnio

[`agent-evals.py`](../../../lesson-3-agent-evals/agent-evals.py) įgyvendina šešių žingsnių grandinę. Štai ką atlieka kiekvienas žingsnis
ir kodėl.

### 1 žingsnis – paleiskite darbo eigą ir stebėkite atsakymų ID

Pavyzdyje perduodama `store=True` kiekvieno agento numatytosioms parinktims ir paleidžiama darbo eiga `workflow.run(query, stream=True)`. Kiekvienam agentui įrašomas kiekvienas atskiras `AgentResponseUpdate.response_id`. Atsakymo ID identifikuoja vieną išsaugotą modelio atsakymą, o ne visą pokalbį. Išsaugoti atsakymai yra pirminė
vertinimo medžiaga – vertinate *tikrus* gamybinėmis sąlygomis gautus atsakymus, o ne iš naujo sugeneruotus
atsakymus.

### 2 žingsnis – apibendrinkite užfiksuotus duomenis

Trumpai parodoma, kiek atsakymų pateikė kiekvienas agentas, kad galėtumėte patikrinti, ar darbo eiga
iš tikrųjų panaudojo agentus, kuriuos norite vertinti.

### 3 žingsnis – gaukite galutinius atsakymus

Kiekvieno agento paskutinis `response_id` atsakymas gaunamas per projektui skirtą su „OpenAI“ suderinamą
klientą (`project_client.get_openai_client().responses.retrieve(...)`) ir taip galite peržiūrėti
tekstą, kuris bus vertinamas.

### 4 žingsnis – sukurkite vertinimą

Vertinimas atliekamas naudojant keturis **įtaisytuosius „Foundry“ vertinimo įrankius**:

| Vertinimo įrankis | `evaluator_name` | Ką jis matuoja |
|-----------|------------------|------------------|
| Aktualumas | `builtin.relevance` | Ar atsakymas atitinka naudotojo užklausą? |
| Pagrįstumas | `builtin.groundedness` | Ar atsakymą pagrindžia gauti/įrankių duomenys (ir ar jame nėra haliucinacijų)? |
| Įrankio iškvietimo tikslumas | `builtin.tool_call_accuracy` | Ar iškviesti tinkami įrankiai su tinkamais argumentais? |
| Įrankio išvesties panaudojimas | `builtin.tool_output_utilization` | Ar agentas iš tikrųjų panaudojo įrankių rezultatus atsakyme? |

Kiekvienas vertinimo įrankis inicijuojamas naudojant diegimą, nurodytą `AZURE_AI_MODEL_DEPLOYMENT_NAME`.

> **Kodėl pasirinkti būtent šie keturi??** Aktualumas ir pagrįstumas vertina *atsakymo kokybę*; du įrankių naudojimo
> vertinimo įrankiai vertina *agentų elgseną* – aspektą, kurio tradicinėms NLP metrikoms visiškai nepavyksta užfiksuoti. Sistemoje, kurioje
> naudojami įrankiai ir keli agentai, tikrosios regresijos dažnai slypi būtent įrankių metrikose.

### 5 žingsnis – vykdykite vertinimą

Užfiksuoti `response_id`atsakymai perduodami įrankiui `evals.runs.create(...)` kaip duomenų šaltinis. Tada
tarnyba iš naujo pateikia kiekvieną išsaugotą atsakymą visiems vertinimo įrankiams.

### 6 žingsnis – stebėkite ir peržiūrėkite rezultatus

Baigus vykdyti, pavyzdyje parodomas rezultatų skaičius ir
**`report_url`** – tiesioginė nuoroda į „Foundry“ portalą, kuriame galite peržiūrėti kiekvienos metrikos įverčius,
sėkmių/ir nesėkmių skaičių bei atskirus vertintus atsakymus. Nepavykus arba atšaukus vykdymą, pateikiama klaida. Pavyzdyje tikrinimas nutraukiamas po 15 minučių; tai **ne** atšaukia vykdymo debesyje. Norėdami patikrinti portalą, naudokite parodytą ID.

---

## Paleiskite

```bash
python lesson-3-agent-evals/agent-evals.py
```

Pagal numatytuosius nustatymus vertinama pirmoji pavyzdinė užklausa
(`"I'm new here! Has anyone worked at Microsoft here?"`). Dar dvi mokymosi ir programavimo pavyzdinės užklausos
įtrauktos į `run_evaluation_workflow()` – pakeiskite `query` kintamąjį, kad išbandytumėte maršrutizavimo scenarijus
ir vienu vykdymu išbandytumėte daugiau agentų.

Numatoma konsolės eiga:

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

## Stebimumas ir sekimas

Vertinimai parodo, *kaip gerai* buvo atsakyta, o **stebimumas** parodo, *kas įvyko*
iki atsakymų pateikimo. Vertinimo scenarijuje naudojami išsaugotų atsakymų ID, sekimas neįjungiamas ir „Application Insights“ išteklius nebūtinas. Norėdami jį įjungti, prijunkite „Application Insights“ prie projekto, įdiekite pasirenkamą eksportavimo komponentą virtualiojoje aplinkoje ir vieną kartą jį įjunkite faile `create_agents`, iškart po sukūrimo `triage_client`:

```bash
python -m pip install "azure-monitor-opentelemetry>=1.8.10,<2"
```

```python
await triage_client.configure_azure_monitor(enable_sensitive_data=False)
```

Naudokite sekimą, kad ištirtumėte prastą įvertį: pavyzdžiui, ar darbuotojų agentas apskritai iškvietė failų paiešką? Dirbant su tikrais darbuotojų duomenimis, neįrašinėkite slapto turinio. Telemetrijos priėmimas ir saugojimas gali kainuoti.

---

## Nuo „veikia“ iki „gerai“: kaip tai taikyti praktikoje

- **Išleidimo patikra.** Prieš
  išleisdami naują raginimą ar modelį, įvertinkite jį naudodami fiksuotą reprezentatyvių užklausų rinkinį. Palyginkite įverčius su ankstesne versija – jų sumažėjimą laikykite
  regresija.
- **Naktinis kokybės stebėjimas.** Suplanuokite vertinimą, kad aptiktumėte duomenų ar priklausomybių nulemtą
  pokyčių poveikį.
- **Derinkite su greitaisiais testais.** Paleiskite [4 pamokos greitąjį testą](../lesson-4-agentdeployment/README.md#smoke-testing-the-hosted-agent-ci-gate)
  įdiegtame galiniame punkte. Gilesniam kokybės patikrinimui naudokite suplanuotus vertinimus arba atlikite juos prieš išleidimą; šiame kurse nė vienas tiesioginis patikrinimas nevykdomas automatiškai kiekvieno sujungimo metu.

---

## Pastaba apie SDK suderinamumą

Pavyzdyje naudojamas projektui skirtas „OpenAI“ klientas ir [išsaugotų atsakymų vertinimo sutartis](https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/cloud-evaluation-deployed-interactions). Atlikdami šią apžvalgą, palikite kurse nurodytas priklausomybių versijas. Jei konkrečios įrankio metrikos įverčio nėra, patikrinkite, ar atsakyme iš tikrųjų buvo iškviestas įrankis arba panaudota jo išvestis; vien perdavimo atsakymas nėra išsamus atsakymas.

„OpenAI“ klientų biblioteka gali pateikti įspėjimą apie nebenaudojamą „OpenAI Evals“ API. Šiame pavyzdyje iškviečiamas **jūsų „Foundry“ projekto galinis punktas,**, o ne `api.openai.com`; „Azure“ tarnybos sutartį rasite anksčiau pateiktame „Microsoft Foundry“ vadove.

---

## Kas toliau?

Vertinimas nesibaigia paleidus sistemą. [12 pamokoje](../lesson-12-production-monitoring/README.md) nuolat vertinant įvertinamas veikiančios sistemos srautas, [9 pamokoje](../lesson-9-agent-optimizer/README.md) naudojamas vertinimo duomenų rinkinys agentui automatiškai tobulinti (peržiūros versijoje), o [13 pamokoje](../lesson-13-agent-cicd/README.md) vertinimai ir greitieji testai paverčiami užklausų sujungimo patikromis.

---

## Ištekliai

- [Generatyvinio DI modelių ir programų vertinimas („Microsoft Learn“)](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/evaluation-approach-gen-ai)
- [Įtaisyti generatyvinio DI vertinimo įrankiai](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/evaluation-evaluators/agent-evaluators)
- [Stebimumas „Microsoft Foundry“](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/observability)
- [„Microsoft Agent Framework“](https://github.com/microsoft/agent-framework)
- [Agentų perdavimo orkestravimas](https://learn.microsoft.com/en-us/agent-framework/workflows/orchestrations/handoff)
- [„Foundry Agent Service“ apžvalga](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Raginimais pagrįsti agentai „Foundry Agent Service“](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [„Microsoft Copilot“ karkaso naudojimas su raginimais pagrįstais agentais (peržiūros versija)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [„Microsoft Copilot“ karkaso ir priglobtų agentų atsparumo pristatymas](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agentai, veikiantys naudojant „Microsoft Copilot“ karkasą „Copilot Studio“](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Deklaratyviųjų ir pasirinktinio modulio agentų palyginimas „Microsoft 365 Copilot“](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [„Microsoft Agent Framework“ integravimas su „Foundry Agent Service“](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Agentų sekimo apžvalga ir išlaidų aspektai](https://learn.microsoft.com/en-us/azure/foundry/observability/concepts/trace-agent-concept)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Atsakomybės apribojimas**:
Šis dokumentas buvo išverstas naudojant dirbtinio intelekto vertimo paslaugą [Co-op Translator](https://github.com/Azure/co-op-translator). Nors siekiame tikslumo, prašome atkreipti dėmesį, kad automatiniai vertimai gali turėti klaidų ar netikslumų. Originalus dokumentas jo gimtąja kalba laikomas autoritetingu šaltiniu. Svarbiai informacijai rekomenduojama naudoti profesionalų žmogiškąjį vertimą. Mes neatsakome už jokius nesusipratimus ar neteisingą interpretaciją, kilusią naudojantis šiuo vertimu.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->