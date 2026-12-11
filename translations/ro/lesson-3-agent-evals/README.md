# Lecția 3: Evaluarea agenților cu Microsoft Foundry

Bun venit la a treia lecție din **"Crearea agenților AI de la zero până la producție"** curs!

În [Lecția 2](../lesson-2-agent-development/README.md) ai creat agenți. În această lecție
vei învăța cum să răspunzi la o întrebare mult mai dificilă: **sunt ei buni?** Lansarea unui agent care
rulează este ușoară; să știi dacă direcționează corect solicitările, dacă se bazează pe datele tale și dacă își folosește
instrumentele în mod corespunzător este ceea ce deosebește o demonstrație de un sistem de producție.

În această lecție vom aborda:

- De ce este importantă evaluarea agenților și prin ce diferă de testarea tradițională
- Diferența dintre **observabilitate**, **testele de funcționare**, și **evaluări**
- Fluxul de lucru multi-agent pe care îl vom măsura
- Evaluatorii integrați în **Microsoft Foundry** (relevanță, fundamentare, precizia apelurilor către instrumente, utilizarea rezultatelor instrumentelor)
- O prezentare pas cu pas a fluxului de evaluare în [`agent-evals.py`](../../../lesson-3-agent-evals/agent-evals.py)
- Cum să îl rulezi și să citești rezultatele

---

## De ce să evaluăm agenții?

Un test unitar tradițional verifică dacă `add(2, 2) == 4`. Agenții nu funcționează astfel — aceeași
solicitare poate genera formulări diferite de fiecare dată, instrumentele pot fi apelate în ordini diferite, iar
„corectitudinea” este adesea o chestiune de grad, nu o valoare booleană. Nu poți verifica potrivirea exactă a șirurilor de caractere.

În schimb, evaluezi agenții pe baza unor **dimensiuni ale calității** folosind *evaluatori* (pe bază de modele
numiți și „LLM-as-a-judge”) precum și verificări deterministe ale utilizării instrumentelor. Astfel poți afla lucruri precum:

- Răspunsul a abordat într-adevăr întrebarea? (**relevanță**)
- Răspunsul este susținut de datele obținute sau a halucinat agentul? (**fundamentare**)
- A apelat agentul instrumentul potrivit cu argumentele potrivite? (**precizia apelurilor către instrumente**)
- A folosit agentul rezultatul returnat de instrument? (**utilizarea rezultatelor instrumentelor**)

### Trei niveluri complementare ale calității

Acestea nu sunt tehnici concurente — un agent de producție le folosește pe toate trei:

| Nivel | Întrebarea la care răspunde | Cost | Când se execută | Abordat în |
|-------|--------------------|------|--------------|------------|
| **Observabilitate / și trasare** | *Ce a făcut agentul, pas cu pas?* | Ingestia și păstrarea telemetriei pot genera costuri | Continuu în producție, după configurare | Această lecție |
| **Teste de funcționare** | *Este agentul accesibil și respectă solicitarea de bază??* | Unul sau mai multe apeluri live către model | Manual, după implementare, în acest curs | [Lecția 4](../lesson-4-agentdeployment/README.md#smoke-testing-the-hosted-agent-ci-gate) |
| **Evaluări** | *Cât de **bune** sunt răspunsurile?* | Mai lente, cu costuri calculate în funcție de utilizarea modelului | La cerere / noaptea / înainte de lansare | Această lecție |

Testele de funcționare răspund la întrebarea „s-a stricat?”; evaluările răspund la întrebarea „este bun?”. Ai nevoie de ambele.

---

## Cerințe preliminare

1. Ai parcurs [Lecția 2](../lesson-2-agent-development/README.md) (agenți + depozit vectorial).
2. Un **proiect Microsoft Foundry** cu rolul **Foundry User** și o implementare de chat pentru modelul evaluator. Consultă [cerințele preliminare pentru evaluare în cloud](https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/cloud-evaluation#prerequisites).
3. **Azure CLI** autentificat: `az login`.
4. **Python 3.12+** și mediul virtual din Lecția 2 activat. Din rădăcina depozitului:

   ```bash
   python -m pip install -r requirements.txt
   ```

5. Reutilizează variabilele de la rădăcina depozitului `.env`:

   | Variabilă | Scop |
   |----------|---------|
   | `FOUNDRY_PROJECT_ENDPOINT` | Punctul final al proiectului Foundry (`https://<account>.services.ai.azure.com/api/projects/<project>`). Citit de `FoundryChatClient` **și de** asistentul de evaluare. |
   | `FOUNDRY_MODEL` | Implementarea modelului pe care **rulează** agenții (de ex. `gpt-5.1`). |
   | `FOUNDRY_CODING_MODEL` | Implementarea pentru solicitările de programare (are valoarea implicită `gpt-5-codex`). |
   | `VECTOR_STORE_ID` | Depozitul vectorial cu directorul angajaților, creat în Lecția 2 |
   | `AZURE_AI_MODEL_DEPLOYMENT_NAME` | Implementarea modelului folosită **de evaluatori** (are valoarea implicită `FOUNDRY_MODEL`, apoi `gpt-5.1`) |

> Evaluatorii sunt, la rândul lor, alimentați de un model, așa că `AZURE_AI_MODEL_DEPLOYMENT_NAME`
> stabilește implementarea care face evaluarea — nu trebuie să fie același model pe care îl folosesc
> agenții.

---

## Fluxul de lucru pe care îl evaluăm

Pentru a evalua ceva, trebuie mai întâi să îl rulezi. În această lecție refolosim **fluxul de lucru pentru integrarea dezvoltatorilor**
cu mai mulți agenți: un **coordonator de triere** deleagă sarcinile către trei specialiști.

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

Fluxul de lucru este construit folosind orchestrarea **de tip handoff** din Microsoft Agent Framework. Ideea
esențială pentru evaluare este că **fiecare tură a agentului este păstrată pe server** și identificată printr-un
`response_id`. Aceste ID-uri sunt cele pe care le transmitem serviciului de evaluare.

---

## Fluxul de evaluare, pas cu pas

[`agent-evals.py`](../../../lesson-3-agent-evals/agent-evals.py) implementează un flux de șase pași. Iată ce face fiecare pas
și de ce.

### Pasul 1 — Rulează fluxul de lucru și urmărește ID-urile răspunsurilor

Exemplul transmite `store=True` în opțiunile implicite ale fiecărui agent și rulează `workflow.run(query, stream=True)`. Pentru fiecare agent, înregistrează fiecare `AgentResponseUpdate.response_id`distinct. Un ID de răspuns identifică un răspuns de model stocat, nu o conversație întreagă. Răspunsurile păstrate sunt
materialul brut pentru evaluare — evaluezi *răspunsuri reale,* similare celor din producție, nu răspunsuri
regenerate.

### Pasul 2 — Rezumă datele capturate

Un rezumat rapid afișează numărul de răspunsuri generate de fiecare agent, astfel încât să poți confirma că fluxul de lucru
a exercitat agenții pe care intenționezi să îi evaluezi.

### Pasul 3 — Obține răspunsurile finale

ultim răspuns al fiecărui agent `response_id` este preluat prin clientul compatibil cu OpenAI al proiectului
client (`project_client.get_openai_client().responses.retrieve(...)`) ca să poți previzualiza
textul care va fi evaluat.

### Pasul 4 — Creează evaluarea

O evaluare este creată cu patru **evaluatori Foundry integrați**:

| Evaluator | `evaluator_name` | Ce măsoară |
|-----------|------------------|------------------|
| Relevanță | `builtin.relevance` | Răspunde răspunsul solicitării utilizatorului? |
| Fundamentare | `builtin.groundedness` | Este răspunsul susținut de datele obținute din/instrumente (sau este halucinat?)? |
| Precizia apelurilor către instrumente | `builtin.tool_call_accuracy` | Au fost apelate instrumentele potrivite cu argumentele potrivite? |
| Utilizarea rezultatelor instrumentelor | `builtin.tool_output_utilization` | A folosit agentul rezultatele instrumentelor în răspunsul său? |

Fiecare evaluator este inițializat cu implementarea specificată de `AZURE_AI_MODEL_DEPLOYMENT_NAME`.

> **De ce tocmai acești patru?** Relevanța și fundamentarea măsoară *calitatea răspunsului*; Cei doi evaluatori pentru instrumente
> măsoară *comportamentul agentului* — aspectul pe care valorile NLP tradiționale îl ignoră complet. În cazul unui sistem
> multi-agent care folosește instrumente, valorile pentru instrumente sunt adesea locul în care se ascund regresiile reale.

### Pasul 5 — Rulează evaluarea

Răspunsurile capturate `response_id`sunt transmise către `evals.runs.create(...)` ca sursă de date. Serviciul
reprocesează fiecare răspuns stocat prin fiecare evaluator.

### Pasul 6 — Monitorizează și citește rezultatele

La finalizare, exemplul afișează numărul de rezultate și un
**`report_url`** — un link direct către portalul Foundry, unde poți inspecta scorurile fiecărei valori,
numărul de/reușite/eșecuri și răspunsurile evaluate individual. O rulare eșuată sau anulată generează o eroare. Exemplul oprește interogarea după 15 minute; acest lucru **nu** anulează rularea în cloud. Folosește ID-ul afișat pentru a verifica portalul.

---

## Rulează-l

```bash
python lesson-3-agent-evals/agent-evals.py
```

În mod implicit, evaluează prima interogare de exemplu
(`"I'm new here! Has anyone worked at Microsoft here?"`). Alte două interogări de exemplu pentru învățare și programare
sunt incluse în `run_evaluation_workflow()` — înlocuiește variabila `query` pentru a încerca scenarii de direcționare
care exercită mai mulți agenți într-o singură rulare.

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
pentru a le produce. Scriptul de evaluare folosește ID-urile răspunsurilor stocate și nu activează trasarea și nici nu necesită o resursă Application Insights. Pentru a o activa, conectează Application Insights la proiect, instalează exportatorul opțional în mediul virtual și activează-l o dată în `create_agents`, imediat după construirea `triage_client`:

```bash
python -m pip install "azure-monitor-opentelemetry>=1.8.10,<2"
```

```python
await triage_client.configure_azure_monitor(enable_sensitive_data=False)
```

Folosește trasarea pentru a investiga un scor slab: de exemplu, a apelat agentul pentru angajați funcția de căutare în fișiere? Dezactivează înregistrarea conținutului sensibil când lucrezi cu date reale despre angajați. Ingestia și păstrarea telemetriei pot genera costuri.

---

## De la „rulează” la „bun”: cum folosești evaluarea în practică

- **Criteriu de lansare.** Rulează evaluări pe un set fix de interogări reprezentative înainte de
  a promova un prompt sau un model nou. Compară scorurile cu versiunea anterioară — consideră o scădere o
  regresie.
- **Indicator nocturn al calității.** Programează evaluarea pentru a detecta abateri cauzate de modificări ale datelor sau ale
  dependențelor.
- **Folosește-le împreună cu testele de funcționare.** Rulează [testul de funcționare din Lecția 4](../lesson-4-agentdeployment/README.md#smoke-testing-the-hosted-agent-ci-gate)
  împotriva unui punct final implementat. Folosește evaluările conform unui program sau înainte de lansare pentru o verificare mai aprofundată a calității; în acest curs, niciuna dintre verificările live nu rulează automat la fiecare îmbinare.

---

## Notă privind compatibilitatea SDK-ului

Exemplul folosește clientul OpenAI asociat proiectului și [contractul de evaluare a răspunsurilor stocate](https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/cloud-evaluation-deployed-interactions). Respectă dependențele fixate ale cursului când urmezi pașii. Dacă o valoare specifică instrumentelor nu are scor, verifică dacă răspunsul respectiv a inclus un apel către instrument sau rezultatul acestuia; un răspuns care doar deleagă sarcina nu este un răspuns complet.

Biblioteca client OpenAI poate emite un avertisment de depreciere privind API-ul Evals al OpenAI. Acest exemplu apelează **punctul final al proiectului tău Foundry,**, nu `api.openai.com`; folosește ghidul Microsoft Foundry de mai sus pentru contractul serviciului Azure.

---

## Ce urmează

Evaluarea nu se oprește la lansare. [Lecția 12](../lesson-12-production-monitoring/README.md) evaluează traficul live prin evaluare continuă, [Lecția 9](../lesson-9-agent-optimizer/README.md) folosește un set de date de evaluare pentru a îmbunătăți automat un agent (în versiune preliminară), iar [Lecția 13](../lesson-13-agent-cicd/README.md) transformă evaluările și testele de funcționare în criterii de acceptare pentru cererile de integrare.

---

## Resurse

- [Evaluarea modelelor și aplicațiilor de IA generativă (Microsoft Learn)](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/evaluation-approach-gen-ai)
- [Evaluatori integrați pentru IA generativă](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/evaluation-evaluators/agent-evaluators)
- [Observabilitate în Microsoft Foundry](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/observability)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [Orchestrarea delegării sarcinilor între agenți](https://learn.microsoft.com/en-us/agent-framework/workflows/orchestrations/handoff)
- [Prezentare generală a Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Agenți prompt în Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Utilizarea infrastructurii Microsoft Copilot cu agenți prompt (versiune preliminară)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Anunțul despre infrastructura Microsoft Copilot și reziliența agenților găzduiți](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agenți susținuți de infrastructura Microsoft Copilot în Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Compararea agenților declarativi și a celor cu motor personalizat pentru Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integrarea Microsoft Agent Framework cu Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Prezentare generală a trasării agenților și considerații privind costurile](https://learn.microsoft.com/en-us/azure/foundry/observability/concepts/trace-agent-concept)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Declinare a responsabilității**:
Acest document a fost tradus folosind serviciul de traducere AI [Co-op Translator](https://github.com/Azure/co-op-translator). În timp ce ne străduim pentru acuratețe, vă rugăm să rețineți că traducerile automate pot conține erori sau inexactități. Documentul original în limba sa nativă trebuie considerat sursa autorizată. Pentru informații critice, se recomandă traducerea profesională realizată de un om. Nu ne asumăm responsabilitatea pentru eventualele neînțelegeri sau interpretări greșite care decurg din utilizarea acestei traduceri.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->