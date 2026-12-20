# Lecția 3: Evaluarea agenților cu Microsoft Foundry

Bun venit la a treia lecție din cursul **"Construirea agenților AI de la zero până la producție"** !!

În [Lecția 2](../lesson-2-agent-development/README.md) ai construit agenți. În această lecție vei
învăța cum să răspunzi la o întrebare mult mai dificilă: **sunt ei buni?** Să lansezi un agent care
funcționează este ușor; să știi dacă direcționează corect solicitările, rămâne ancorat în datele tale și își folosește
instrumentele în mod corespunzător este ceea ce deosebește o demonstrație de un sistem de producție.

În această lecție vom aborda:

- De ce contează evaluarea agenților și prin ce diferă de testarea tradițională
- Diferența dintre **observabilitate**, **testele smoke**, și **evaluări**
- Fluxul de lucru multi-agent pe care îl vom măsura
- Evaluatorii integrați în **Microsoft Foundry** (relevanță, ancorare, acuratețea apelurilor de instrumente, utilizarea rezultatelor instrumentelor)
- O prezentare pas cu pas a fluxului de evaluare din [`agent-evals.py`](../../../lesson-3-agent-evals/agent-evals.py)
- Cum să-l rulezi și să citești rezultatele

---

## De ce să evaluăm agenții?

Un test unitar tradițional verifică dacă `add(2, 2) == 4`. Agenții nu funcționează așa — același
prompt poate genera formulări diferite de fiecare dată, instrumentele pot fi apelate în altă ordine, iar
„corect” este adesea o chestiune de grad, nu o valoare booleană. Nu poți verifica șiruri exacte.

În schimb, evaluezi agenții pe baza unor **dimensiuni ale calității** folosind *evaluatori bazați pe modele* (numiți și
„LLM-as-a-judge”) precum și verificări deterministe privind utilizarea instrumentelor. Astfel poți afla, de exemplu:

- A răspunsul la întrebare? (**relevanță**)
- Este răspunsul susținut de datele recuperate sau a halucinat agentul? (**ancorare**)
- A apelat agentul instrumentul potrivit cu argumentele potrivite? (**acuratețea apelurilor de instrumente**)
- A folosit agentul efectiv ceea ce a returnat instrumentul? (**utilizarea rezultatelor instrumentelor**)

### Trei niveluri complementare ale calității

Acestea nu sunt tehnici concurente — un agent de producție le folosește pe toate trei:

| Nivel | Întrebarea la care răspunde | Cost | Când se execută | Abordat în |
|-------|--------------------|------|--------------|------------|
| **Observabilitate / și trasare** | *Ce a făcut agentul, pas cu pas?* | Colectarea și păstrarea telemetriei pot implica taxe | Continuu în producție, după configurare | Această lecție |
| **Teste smoke** | *Este agentul accesibil și respectă instrucțiunile de bază??* | Unul sau mai multe apeluri către modelul activ | Manual, după implementare, în acest curs | [Lecția 4](../lesson-4-agentdeployment/README.md#smoke-testing-the-hosted-agent-ci-gate) |
| **Evaluări** | *Cât de **bune** sunt răspunsurile?* | Mai lente, costul depinde de utilizarea modelului | La cerere / noaptea / înainte de lansare | Această lecție |

Testele smoke răspund la întrebarea „s-a stricat?”; evaluările răspund la întrebarea „este bun?”. Ai nevoie de ambele.

---

## Cerințe preliminare

1. Ai finalizat [Lecția 2](../lesson-2-agent-development/README.md) (agenți + magazin vectorial).
2. Un **proiect Microsoft Foundry** cu rolul **Foundry User** și o implementare de chat pentru evaluator. Consultă [cerințele preliminare pentru evaluarea în cloud](https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/cloud-evaluation#prerequisites).
3. **Azure CLI** autentificat: `az login`.
4. **Python 3.12+** și mediul virtual din Lecția 2 activat. Din rădăcina depozitului:

   ```bash
   python -m pip install -r requirements.txt
   ```

5. Reutilizează variabilele din rădăcina depozitului `.env`:

   | Variabilă | Scop |
   |----------|---------|
   | `FOUNDRY_PROJECT_ENDPOINT` | Punctul final al proiectului Foundry (`https://<account>.services.ai.azure.com/api/projects/<project>`). Citit de `FoundryChatClient` **și** de instrumentul auxiliar de evaluare al agenților. |
   | `FOUNDRY_MODEL` | Implementarea modelului pe care **rulează** agenții (de ex. `gpt-5.1`). |
   | `FOUNDRY_CODING_MODEL` | Implementarea pentru solicitările de cod (are valoarea implicită `gpt-5-codex`). |
   | `VECTOR_STORE_ID` | Magazinul vectorial cu directorul angajaților creat în Lecția 2 |
   | `AZURE_AI_MODEL_DEPLOYMENT_NAME` | Implementarea modelului utilizată **de evaluatori** (are valoarea implicită `FOUNDRY_MODEL`, apoi `gpt-5.1`) |

> Evaluatorii sunt ei înșiși bazați pe un model, așadar `AZURE_AI_MODEL_DEPLOYMENT_NAME`
> controlează ce implementare efectuează evaluarea — nu este necesar să fie același model pe care îl folosesc
> agenții tăi.

---

## Fluxul de lucru pe care îl evaluăm

Pentru a evalua ceva, trebuie mai întâi să-l rulezi. În această lecție reutilizăm fluxul de lucru **Developer Onboarding**
multi-agent: un coordonator de **triere** predă solicitarea celor trei specialiști.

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

Fluxul de lucru este construit cu orchestrarea **handoff** din Microsoft Agent Framework. Ideea
esențială pentru evaluare este că **fiecare tură a agentului este păstrată pe server** și identificată printr-un
`response_id`. Aceste ID-uri sunt cele pe care le transmitem serviciului de evaluare.

---

## Fluxul de evaluare, pas cu pas

[`agent-evals.py`](../../../lesson-3-agent-evals/agent-evals.py) implementează un flux de lucru în șase pași. Iată ce face fiecare pas
și de ce.

### Pasul 1 — Rulează fluxul de lucru și înregistrează ID-urile răspunsurilor

Exemplul transmite `store=True` în opțiunile implicite ale fiecărui agent și rulează `workflow.run(query, stream=True)`. Pentru fiecare agent, înregistrează fiecare `AgentResponseUpdate.response_id`distinct. Un ID de răspuns identifică un răspuns de model stocat, nu o conversație întreagă. Răspunsurile păstrate sunt materialul brut
pentru evaluare — evaluezi răspunsuri *reale* cu aspectul celor din producție, nu răspunsuri
generate din nou.

### Pasul 2 — Rezumă datele capturate

Un rezumat rapid afișează câte răspunsuri a produs fiecare agent, astfel încât să poți confirma că fluxul de lucru
a folosit efectiv agenții pe care vrei să-i evaluezi.

### Pasul 3 — Preia răspunsurile finale

Ultimul `response_id` este preluat pentru fiecare agent prin clientul
compatibil cu OpenAI al proiectului (`project_client.get_openai_client().responses.retrieve(...)`) astfel încât să poți previzualiza
textul care va fi evaluat.

### Pasul 4 — Creează evaluarea

O evaluare este creată cu patru evaluatori **integrați în Foundry**:

| Evaluator | `evaluator_name` | Ce măsoară |
|-----------|------------------|------------------|
| Relevanță | `builtin.relevance` | Răspunde răspunsul solicitării utilizatorului? |
| Ancorare | `builtin.groundedness` | Este răspunsul susținut de datele recuperate/din instrumente (și nu este halucinat)? |
| Acuratețea apelurilor de instrumente | `builtin.tool_call_accuracy` | Au fost apelate instrumentele potrivite cu argumentele potrivite? |
| Utilizarea rezultatelor instrumentelor | `builtin.tool_output_utilization` | A folosit agentul efectiv rezultatele instrumentelor în răspunsul său? |

Fiecare evaluator este inițializat cu implementarea specificată de `AZURE_AI_MODEL_DEPLOYMENT_NAME`.

> **De ce acești patru?** Relevanța și ancorarea măsoară *calitatea răspunsului*; Cei doi evaluatori pentru instrumente
> măsoară *comportamentul agentului* — aspectul pe care metricile NLP tradiționale îl ignoră complet. Într-un sistem
> multi-agent care folosește instrumente, metricile instrumentelor sunt adesea locul în care se ascund regresiile reale.

### Pasul 5 — Rulează evaluarea

Răspunsurile `response_id`capturate sunt transmise către `evals.runs.create(...)` ca sursă de date. Serviciul
reprocesează fiecare răspuns stocat prin fiecare evaluator.

### Pasul 6 — Monitorizează și citește rezultatele

La finalizare, exemplul afișează numărul rezultatelor și un
**`report_url`** — link direct către portalul Foundry, unde poți inspecta scorurile fiecărei metrici,
numărul de reușite/și de eșecuri, precum și răspunsurile evaluate individual. O execuție eșuată sau anulată generează o eroare. Exemplul oprește interogarea după 15 minute; acest lucru **nu** anulează execuția din cloud. Folosește ID-ul afișat pentru a verifica portalul.

---

## Rulează-l

```bash
python lesson-3-agent-evals/agent-evals.py
```

În mod implicit, evaluează prima interogare de exemplu
(`"I'm new here! Has anyone worked at Microsoft here?"`). Alte două interogări de exemplu, pentru învățare și programare,
sunt incluse în `run_evaluation_workflow()` — înlocuiește variabila `query` pentru a încerca scenarii de rutare
care folosesc mai mulți agenți într-o singură execuție.

Fluxul așteptat în consolă:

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

## Observabilitate și trasare

Evaluările îți spun *cât de bune* au fost răspunsurile; **observabilitatea** îți spune *ce s-a întâmplat*
pentru a le produce. Scriptul de evaluare folosește ID-uri de răspuns stocate și nu activează trasarea și nici nu necesită o resursă Application Insights. Pentru a o activa, conectează Application Insights la proiect, instalează exportatorul opțional în mediul virtual și activează-l o singură dată în `create_agents`, imediat după construirea `triage_client`:

```bash
python -m pip install "azure-monitor-opentelemetry>=1.8.10,<2"
```

```python
await triage_client.configure_azure_monitor(enable_sensitive_data=False)
```

Folosește trasarea pentru a investiga un scor slab: de exemplu, a apelat agentul pentru angajați căutarea de fișiere? Nu înregistra conținut sensibil când lucrezi cu date reale despre angajați. Colectarea și păstrarea telemetriei pot implica taxe.

---

## De la „rulează” la „bun”: cum folosești asta în practică

- **Criteriu de promovare înainte de lansare.** Rulează evaluări pe un set fix de interogări reprezentative înainte de
  a promova un prompt sau un model nou. Compară scorurile cu versiunea anterioară — consideră o scădere o
  regresie.
- **Semnal de calitate nocturn.** Programează evaluarea pentru a detecta abateri cauzate de modificări ale datelor sau ale
  dependențelor.
- **Asociază cu testele smoke.** Rulează testul smoke din [Lecția 4](../lesson-4-agentdeployment/README.md#smoke-testing-the-hosted-agent-ci-gate)
  pentru un punct final implementat. Folosește evaluările periodic sau înainte de lansare pentru o verificare mai aprofundată a calității; în acest curs, niciuna dintre verificările live nu se execută automat la fiecare îmbinare.

---

## Notă privind compatibilitatea SDK-ului

Exemplul folosește clientul OpenAI asociat proiectului și [contractul de evaluare a răspunsurilor stocate](https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/cloud-evaluation-deployed-interactions). Păstrează dependențele fixate ale cursului când urmezi prezentarea. Dacă o metrică specifică instrumentelor nu are scor, verifică dacă răspunsul respectiv a inclus efectiv un apel de instrument sau rezultatul acestuia; un răspuns care conține doar predarea solicitării nu este un răspuns complet.

Biblioteca client OpenAI poate afișa un avertisment de depreciere privind API-ul Evals de la OpenAI. Acest exemplu apelează **punctul final al proiectului tău Foundry**, nu `api.openai.com`; folosește ghidul Microsoft Foundry de mai sus pentru contractul serviciului Azure.

---

## Ce urmează

Evaluarea nu se oprește la lansare. [Lecția 12](../lesson-12-production-monitoring/README.md) evaluează traficul live prin evaluare continuă, [Lecția 9](../lesson-9-agent-optimizer/README.md) folosește un set de date de evaluare pentru a îmbunătăți automat un agent în (versiune preliminară), iar [Lecția 13](../lesson-13-agent-cicd/README.md) transformă evaluările și testele smoke în criterii de verificare pentru cererile de modificare.

---

## Resurse

- [Evaluarea modelelor și aplicațiilor de inteligență artificială generativă (Microsoft Learn)](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/evaluation-approach-gen-ai)
- [Evaluatori integrați pentru inteligența artificială generativă](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/evaluation-evaluators/agent-evaluators)
- [Observabilitate în Microsoft Foundry](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/observability)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [Orchestrarea predării între agenți](https://learn.microsoft.com/en-us/agent-framework/workflows/orchestrations/handoff)
- [Prezentarea generală a Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Agenți prompt în Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Utilizarea Microsoft Copilot harness cu agenți prompt (versiune preliminară)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Anunțul Microsoft Copilot harness și reziliența agenților găzduiți](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agenți susținuți de Microsoft Copilot harness în Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Compararea agenților declarativi și a agenților cu motor personalizat pentru Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integrarea Microsoft Agent Framework cu Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Prezentare generală a trasării agenților și considerații privind costurile](https://learn.microsoft.com/en-us/azure/foundry/observability/concepts/trace-agent-concept)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Declinare a responsabilității**:
Acest document a fost tradus folosind serviciul de traducere AI [Co-op Translator](https://github.com/Azure/co-op-translator). În timp ce ne străduim pentru acuratețe, vă rugăm să rețineți că traducerile automate pot conține erori sau inexactități. Documentul original în limba sa nativă trebuie considerat sursa autorizată. Pentru informații critice, se recomandă traducerea profesională realizată de un om. Nu ne asumăm responsabilitatea pentru eventualele neînțelegeri sau interpretări greșite care decurg din utilizarea acestei traduceri.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->