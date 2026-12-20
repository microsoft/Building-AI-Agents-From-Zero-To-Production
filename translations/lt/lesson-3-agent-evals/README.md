# 3 pamoka: agentų vertinimas naudojant Microsoft Foundry

Sveiki atvykę į trečiąją **"„Nuo nulio iki gamybinių AI agentų kūrimo“"** kurso pamoką!

2 [pamokoje](../lesson-2-agent-development/README.md) sukūrėte agentus. Šioje pamokoje
sužinosite, kaip atsakyti į gerokai sudėtingesnį klausimą: **ar jie iš tiesų geri?** Paleisti veikiantį agentą
nesunku; tačiau žinojimas, ar jis tinkamai parenka maršrutą, remiasi jūsų duomenimis ir tinkamai naudoja savo
įrankius, skiria demonstracinę versiją nuo gamybinės sistemos.

Šioje pamokoje aptarsime:

- Kodėl svarbu vertinti agentus ir kuo vertinimas skiriasi nuo tradicinio testavimo
- Skirtumą tarp **stebimumo**, **dūmų testų**, ir **vertinimų**
- Daugelio agentų darbo eigą, kurią matuosime
- Integruotus **Microsoft Foundry vertintuvus** (aktualumą, pagrįstumą, įrankių iškvietimų tikslumą ir įrankių išvesties panaudojimą)
- Nuoseklią vertinimo konvejerio [`agent-evals.py`](../../../lesson-3-agent-evals/agent-evals.py)
- vykdymo ir rezultatų skaitymo instrukciją

---

## Kodėl verta vertinti agentus?

Tradicinis vienetinis testas patikrina, ar `add(2, 2) == 4`. Agentai veikia kitaip — tas pats
raginys kiekvieną kartą gali pateikti skirtingai suformuluotą atsakymą, įrankiai gali būti iškviečiami skirtinga tvarka, o
„teisingumas“ dažnai yra laipsnio, o ne dvejetainis klausimas. Negalite tikrinti tikslių eilučių.

Vietoj to agentus vertinate pagal **kokybės aspektus** naudodami modeliu pagrįstus *vertintuvus* (dar
vadinamus „LLM-as-a-judge“) ir deterministines įrankių naudojimo patikras. Taip sužinosite, pavyzdžiui:

- Ar atsakymas iš tikrųjų atsakė į klausimą? (**aktualumas**)
- Ar atsakymą pagrindžia gauti duomenys, ar agentas haliucinavo? (**pagrįstumas**)
- Ar agentas iškvietė tinkamą įrankį su tinkamais argumentais? (**įrankių iškvietimų tikslumas**)
- Ar agentas iš tikrųjų panaudojo įrankio grąžintus duomenis? (**įrankio išvesties panaudojimas**)

### Trys viena kitą papildančios kokybės vertinimo sritys

Tai ne konkuruojantys metodai — gamybinėje aplinkoje naudojami visi trys:

| Sritis | Į kokį klausimą atsako | Kaina | Kada vykdoma | Aptariama |
|-------|--------------------|------|--------------|------------|
| **Stebimumas / ir sekimas** | *Ką agentas darė, žingsnis po žingsnio?* | Už telemetrijos įtraukimą ir saugojimą gali būti taikomi mokesčiai | Nuolat gamybinėje aplinkoje, atlikus konfigūraciją | Šioje pamokoje |
| **Dūmų testai** | *Ar agentas pasiekiamas ir laikosi pagrindinio raginimo?* | Vienas ar keli tiesioginiai modelio iškvietimai | Šiame kurse – rankiniu būdu, įdiegus | [4 pamoka](../lesson-4-agentdeployment/README.md#smoke-testing-the-hosted-agent-ci-gate) |
| **Vertinimai** | *Kokie **geri** yra atsakymai?* | Lėtesni, apmokestinami pagal modelio naudojimą | Pagal poreikį / kasnakt / prieš išleidimą | Šioje pamokoje |

Dūmų testai atsako į klausimą „ar sugedo?“, o vertinimai – „ar gerai veikia?“. Reikia abiejų.

---

## Būtinosios sąlygos

1. Užbaigta [2 pamoka](../lesson-2-agent-development/README.md) (agentai ir vektorių saugykla).
2. Reikalingas **Microsoft Foundry** projektas su **Foundry User** vaidmeniu ir pokalbių dieginiu vertintuvui. Peržiūrėkite [būtinas debesijos vertinimo sąlygas](https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/cloud-evaluation#prerequisites).
3. **Azure CLI** su autentifikuota sesija: `az login`.
4. **Python 3.12+** ir aktyvinta 2 pamokos virtualiąja aplinka. Iš saugyklos šakninio katalogo:

   ```bash
   python -m pip install -r requirements.txt
   ```

5. Naudokite esamą saugyklos šakninio katalogo `.env`:

   | Kintamasis | Paskirtis |
   |----------|---------|
   | `FOUNDRY_PROJECT_ENDPOINT` | Jūsų Foundry projekto galinis punktas (`https://<account>.services.ai.azure.com/api/projects/<project>`). Jį skaito agentų `FoundryChatClient` **ir** vertinimo pagalbinė programa. |
   | `FOUNDRY_MODEL` | Modelio dieginys, kuriame veikia **agentai** ir (pvz. `gpt-5.1`). |
   | `FOUNDRY_CODING_MODEL` | Dieginys kodavimo užklausoms (naudojamas pagal numatytuosius nustatymus `gpt-5-codex`). |
   | `VECTOR_STORE_ID` | 2 pamokoje sukurta darbuotojų katalogo vektorių saugykla |
   | `AZURE_AI_MODEL_DEPLOYMENT_NAME` | Vertintuvų naudojamas modelio dieginys **vertinimams** (naudojamas pagal numatytuosius nustatymus `FOUNDRY_MODEL`, tada `gpt-5.1`) |

> Patys vertintuvai taip pat veikia naudodami modelį, todėl `AZURE_AI_MODEL_DEPLOYMENT_NAME`
> nustato, kuris dieginys atliks vertinimą — tai nebūtinai turi būti tas pats modelis, kurį naudoja jūsų
> agentai.

---

## Vertinama darbo eiga

Norėdami ką nors įvertinti, pirmiausia turite tai paleisti. Šioje pamokoje vėl naudojama **„Developer Onboarding“**
daugelio agentų darbo eiga: **koordinavimo** agentas perduoda užduotį trims specializuotiems agentams.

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

Darbo eiga sukurta naudojant Microsoft Agent Framework **perdavimo** orkestravimą. Vertinimui svarbu tai,
kad **kiekvieno agento ėjimas išsaugomas serverio pusėje** ir identifikuojamas pagal
`response_id`. Šiuos ID perduodame vertinimo tarnybai.

---

## Vertinimo konvejeris žingsnis po žingsnio

[`agent-evals.py`](../../../lesson-3-agent-evals/agent-evals.py) įgyvendina šešių žingsnių konvejerį. Toliau aprašyta, ką daro kiekvienas žingsnis
ir kodėl.

### 1 žingsnis — paleiskite darbo eigą ir sekite atsakymų ID

Pavyzdyje perduodamas `store=True` kiekvieno agento numatytosioms parinktims ir paleidžiama `workflow.run(query, stream=True)`. Kiekvienam agentui įrašomas kiekvienas unikalus `AgentResponseUpdate.response_id`. Atsakymo ID nurodo vieną išsaugotą modelio atsakymą, o ne visą pokalbį. Išsaugoti atsakymai yra pirminė
medžiaga vertinimui — vertinate *tikrus* gamybinėmis sąlygomis sugeneruotus atsakymus, o ne iš naujo sugeneruotus
atsakymus.

### 2 žingsnis — apibendrinkite užfiksuotus duomenis

Greitoje suvestinėje parodomas kiekvieno agento sugeneruotų atsakymų skaičius, kad galėtumėte patikrinti, ar darbo eiga
iš tikrųjų išbandė agentus, kuriuos ketinate vertinti.

### 3 žingsnis — gaukite galutinius atsakymus

paskutinis kiekvieno agento `response_id` atsakymas gaunamas per projektui skirtą su OpenAI suderinamą
klientą (`project_client.get_openai_client().responses.retrieve(...)`) ir galite peržiūrėti
tekstą, kuris bus vertinamas.

### 4 žingsnis — sukurkite vertinimą

Vertinimas atliekamas naudojant keturis **integruotus Foundry vertintuvus**:

| Vertintuvas | `evaluator_name` | Ką vertina |
|-----------|------------------|------------------|
| Aktualumas | `builtin.relevance` | Ar atsakymas atitinka naudotojo užklausą? |
| Pagrįstumas | `builtin.groundedness` | Ar atsakymą pagrindžia gauti/įrankių duomenys (ir ar jame nėra haliucinacijų?)? |
| Įrankių iškvietimų tikslumas | `builtin.tool_call_accuracy` | Ar iškviesti tinkami įrankiai su tinkamais argumentais? |
| Įrankio išvesties panaudojimas | `builtin.tool_output_utilization` | Ar agentas iš tikrųjų panaudojo įrankių rezultatus savo atsakyme? |

Kiekvienas vertintuvas inicijuojamas naudojant kintamajame nurodytą dieginį `AZURE_AI_MODEL_DEPLOYMENT_NAME`.

> **Kodėl pasirinkti šie keturi vertintuvai?** Aktualumas ir pagrįstumas matuoja *atsakymo kokybę*; du įrankių naudojimo
> vertintuvai matuoja *agentų elgseną* — aspektą, kurio tradiciniai NLP rodikliai visiškai neaprėpia. Naudojant
> įrankius naudojančią daugelio agentų sistemą, būtent įrankių rodikliai dažnai padeda aptikti paslėptus regresijos atvejus.

### 5 žingsnis — vykdykite vertinimą

Užfiksuoti `response_id`atsakymai perduodami `evals.runs.create(...)` kaip duomenų šaltinis. Tada
tarnyba pakartotinai įvertina kiekvieną išsaugotą atsakymą su visais vertintuvais.

### 6 žingsnis — stebėkite ir peržiūrėkite rezultatus

Baigus vykdyti, pavyzdyje atspausdinami rezultatų skaičiai ir
**`report_url`** — tiesioginė nuoroda į Foundry portalą, kurioje galite peržiūrėti kiekvieno rodiklio balus,
išlaikytų/ir neįvykdytų patikrų skaičių bei atskirus įvertintus atsakymus. Jei vykdymas nepavyksta arba atšaukiamas, pateikiama klaida. Pavyzdys nustoja tikrinti būseną po 15 minučių; tai **ne** atšaukia debesijos vykdymo. Pasinaudokite atspausdintu ID ir patikrinkite būseną portale.

---

## Paleiskite

```bash
python lesson-3-agent-evals/agent-evals.py
```

Pagal numatytuosius nustatymus vertinama pirmoji pavyzdinė užklausa
(`"I'm new here! Has anyone worked at Microsoft here?"`). Dar dvi mokymosi ir kodavimo pavyzdinės užklausos
pateiktos faile `run_evaluation_workflow()` — pakeiskite `query` kintamąjį, kad išbandytumėte maršrutizavimo scenarijus
kurie per vieną vykdymą pasitelkia daugiau agentų.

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

Vertinimai parodo, *kokie geri* buvo atsakymai, o **stebimumas** parodo, *kas įvyko*
juos generuojant. Vertinimo scenarijus naudoja išsaugotų atsakymų ID, neįjungia sekimo ir nereikalauja Application Insights ištekliaus. Jei norite tai naudoti, prijunkite Application Insights prie projekto, įdiekite pasirenkamą eksportavimo komponentą virtualiojoje aplinkoje ir įjunkite jį vieną kartą faile `create_agents`, iškart po sukūrimo `triage_client`:

```bash
python -m pip install "azure-monitor-opentelemetry>=1.8.10,<2"
```

```python
await triage_client.configure_azure_monitor(enable_sensitive_data=False)
```

Naudokite sekimą, kad išsiaiškintumėte prasto įvertinimo priežastį: pavyzdžiui, ar darbuotojų agentas apskritai iškvietė failų paiešką? Naudodami tikrus darbuotojų duomenis, išjunkite jautraus turinio įrašymą. Už telemetrijos įtraukimą ir saugojimą gali būti taikomi mokesčiai.

---

## Nuo „veikia“ iki „gerai“: kaip tai pritaikyti praktiškai

- **Prieš išleidimą atliekama patikra.** Prieš
  išleisdami naują raginimą ar modelį, įvertinkite jį naudodami nekintantį reprezentatyvių užklausų rinkinį. Palyginkite rezultatus su ankstesne versija — pablogėjimą laikykite
  regresija.
- **Kasnaktis kokybės signalas.** Suplanuokite vertinimą, kad aptiktumėte duomenų ar priklausomybių
  pokyčių sukeltą nukrypimą.
- **Naudokite kartu su dūmų testais.** Paleiskite [4 pamokos dūmų testą](../lesson-4-agentdeployment/README.md#smoke-testing-the-hosted-agent-ci-gate)
  diegimo galiniame punkte. Gilesniam kokybės patikrinimui naudokite vertinimus pagal tvarkaraštį arba prieš išleidimą; šiame kurse nė viena tiesioginė patikra automatiškai nevykdoma po kiekvieno sujungimo.

---

## Pastaba apie SDK suderinamumą

Pavyzdyje naudojamas projektui skirtas OpenAI klientas ir [išsaugotų atsakymų vertinimo sutartis](https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/cloud-evaluation-deployed-interactions). Vadovaudamiesi instrukcijomis, naudokite kurse nurodytas priklausomybių versijas. Jei konkretaus įrankio rodiklis neturi balo, patikrinkite, ar atsakyme iš tikrųjų buvo iškviestas įrankis arba panaudota jo išvestis; vien užduoties perdavimas nėra išsamus atsakymas.

OpenAI kliento biblioteka gali pateikti pasenusios OpenAI Evals API įspėjimą. Šiame pavyzdyje naudojamas **jūsų Foundry projekto galinis punktas,**, o ne `api.openai.com`; Azure tarnybos sutarties ieškokite pirmiau pateiktame Microsoft Foundry vadove.

---

## Kas toliau

Vertinimas nesibaigia paleidus sistemą. [12 pamokoje](../lesson-12-production-monitoring/README.md) tiesioginis srautas vertinamas nuolatiniu vertinimu, [9 pamokoje](../lesson-9-agent-optimizer/README.md) naudojamas vertinimo duomenų rinkinys, kad agentas būtų automatiškai tobulinamas (peržiūros versijoje), o [13 pamokoje](../lesson-13-agent-cicd/README.md) vertinimai ir dūmų testai tampa ištraukimo užklausų patikros sąlygomis.

---

## Ištekliai

- [Generatyvinio DI modelių ir programų vertinimas (Microsoft Learn)](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/evaluation-approach-gen-ai)
- [Integruoti generatyvinio DI vertintuvai](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/evaluation-evaluators/agent-evaluators)
- [Stebimumas Microsoft Foundry aplinkoje](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/observability)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [Agentų užduočių perdavimo orkestravimas](https://learn.microsoft.com/en-us/agent-framework/workflows/orchestrations/handoff)
- [Foundry Agent Service apžvalga](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Raginimais valdomi agentai Foundry Agent Service aplinkoje](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Microsoft Copilot harness naudojimas su raginimais valdomais agentais (peržiūros versija)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot harness pristatymas ir nuomojamų agentų atsparumas](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Microsoft Copilot harness valdomi agentai Copilot Studio aplinkoje](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Microsoft 365 Copilot deklaratyviųjų ir tinkinto variklio agentų palyginimas](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Microsoft Agent Framework integravimas su Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Agentų sekimo apžvalga ir išlaidų aspektai](https://learn.microsoft.com/en-us/azure/foundry/observability/concepts/trace-agent-concept)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Atsakomybės apribojimas**:
Šis dokumentas buvo išverstas naudojant dirbtinio intelekto vertimo paslaugą [Co-op Translator](https://github.com/Azure/co-op-translator). Nors siekiame tikslumo, prašome atkreipti dėmesį, kad automatiniai vertimai gali turėti klaidų ar netikslumų. Originalus dokumentas jo gimtąja kalba laikomas autoritetingu šaltiniu. Svarbiai informacijai rekomenduojama naudoti profesionalų žmogiškąjį vertimą. Mes neatsakome už jokius nesusipratimus ar neteisingą interpretaciją, kilusią naudojantis šiuo vertimu.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->