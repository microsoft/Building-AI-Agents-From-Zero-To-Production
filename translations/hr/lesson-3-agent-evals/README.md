# Lekcija 3: Evaluacije agenata uz Microsoft Foundry

Dobro došli na treću lekciju tečaja **"Izrada agenata umjetne inteligencije od nule do produkcije"** tečaja!

U [Lekciji 2](../lesson-2-agent-development/README.md) izradili ste agente. U ovoj ćete lekciji
naučiti odgovoriti na mnogo teže pitanje: **jesu li uopće dobri?** Objaviti agenta koji
radi lako je; znati usmjerava li ispravno, ostaje li utemeljen na vašim podacima i upotrebljava li svoje
alate ispravno ono je što razlikuje demonstraciju od produkcijskog sustava.

U ovoj ćemo lekciji obraditi:

- Zašto je evaluacija agenata važna i po čemu se razlikuje od tradicionalnog testiranja
- Razliku između **opažljivosti**, **testova osnovne funkcionalnosti**, i **evaluacija**
- Tijek rada s više agenata koji ćemo mjeriti
- Ugrađene evaluatore u **Microsoft Foundryju** (relevantnost, utemeljenost, točnost poziva alata, iskorištavanje izlaza alata)
- Postupni vodič kroz tijek evaluacije u [`agent-evals.py`](../../../lesson-3-agent-evals/agent-evals.py)
- Kako je pokrenuti i pročitati rezultate

---

## Zašto evaluirati agente?

Tradicionalni jedinični test provjerava da je `add(2, 2) == 4`. Agenti ne funkcioniraju tako — isti
upit može svaki put proizvesti drukčije formuliran odgovor, alati se mogu pozivati različitim redoslijedom, a
„točnost” je često pitanje stupnja, a ne logička vrijednost. Ne možete provjeravati točne nizove znakova.

Umjesto toga, agente evaluirate prema **dimenzijama kvalitete** pomoću evaluatora koji se temelje na modelima *evaluatora* (koji se nazivaju i
„LLM kao sudac”) te determinističkih provjera upotrebe alata. Tako možete saznati, primjerice:

- Je li odgovor doista odgovorio na pitanje? (**relevantnost**)
- Temelje li se odgovori na dohvaćenim podacima ili je agent halucinirao? (**utemeljenost**)
- Je li agent pozvao pravi alat s pravim argumentima? (**točnost poziva alata**)
- Je li agent doista upotrijebio ono što je alat vratio? (**iskorištavanje izlaza alata**)

### Tri komplementarna sloja kvalitete

To nisu konkurentske tehnike — produkcijski agent koristi sve tri:

| Sloj | Na koje pitanje odgovara | Trošak | Kada se pokreće | Obrađeno u |
|-------|--------------------|------|--------------|------------|
| **Opažljivost / i praćenje** | *Što je agent učinio, korak po korak?* | Unos i zadržavanje telemetrijskih podataka mogu se naplaćivati | Kontinuirano u produkciji, nakon konfiguracije | Ova lekcija |
| **Testovi osnovne funkcionalnosti** | *Je li agent dostupan i slijedi li osnovne upute?* | Jedan ili više poziva aktivnog modela | U ovom tečaju ručno, nakon implementacije | [Lekcija 4](../lesson-4-agentdeployment/README.md#smoke-testing-the-hosted-agent-ci-gate) |
| **Evaluacije** | *Koliko **su dobri** odgovori?* | Sporije, naplaćuju se prema potrošnji modela | Na zahtjev / svake noći / prije izdanja | Ova lekcija |

Testovi osnovne funkcionalnosti odgovaraju na pitanje „je li se pokvario?”, a evaluacije na pitanje „je li dobar?”. Potrebno vam je oboje.

---

## Preduvjeti

1. Dovršili ste [Lekciju 2](../lesson-2-agent-development/README.md) (agenti + vektorska pohrana).
2. Projekt u **Microsoft Foundryju** s dodijeljenom ulogom **Foundry User** i implementacijom čavrljanja za suca. Provjerite [preduvjete za evaluaciju u oblaku](https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/cloud-evaluation#prerequisites).
3. **Azure CLI** je autentificiran: `az login`.
4. **Python 3.12+** i aktivirano virtualno okruženje iz Lekcije 2. U korijenskom direktoriju repozitorija:

   ```bash
   python -m pip install -r requirements.txt
   ```

5. Ponovno upotrijebite varijable iz korijenskog direktorija repozitorija `.env`:

   | Varijabla | Namjena |
   |----------|---------|
   | `FOUNDRY_PROJECT_ENDPOINT` | Krajnja točka vašeg projekta u Foundryju (`https://<account>.services.ai.azure.com/api/projects/<project>`). Čitaju je agenti kao `FoundryChatClient` **i** pomoćni program za evaluaciju. |
   | `FOUNDRY_MODEL` | Implementacija modela na kojoj **agenti** rade (npr. `gpt-5.1`). |
   | `FOUNDRY_CODING_MODEL` | Implementacija za zahtjeve povezane s programiranjem (zadana je na `gpt-5-codex`). |
   | `VECTOR_STORE_ID` | Vektorska pohrana direktorija zaposlenika izrađena u Lekciji 2 |
   | `AZURE_AI_MODEL_DEPLOYMENT_NAME` | Implementacija modela koju upotrebljavaju **evaluatori** (zadana je na `FOUNDRY_MODEL`, a zatim `gpt-5.1`) |

> Evaluatori se također pokreću pomoću modela, stoga `AZURE_AI_MODEL_DEPLOYMENT_NAME`
> određuje koja implementacija obavlja prosudbu — ne mora biti isti model koji upotrebljavaju vaši
> agenti.

---

## Tijek rada koji evaluiramo

Da biste nešto evaluirali, najprije to morate pokrenuti. U ovoj se lekciji ponovno upotrebljava tijek rada **Uvođenje razvojnih programera**
s više agenata: koordinator za **trijažu** predaje zadatke trima specijalistima.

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

Tijek rada izrađen je pomoću **predaje** orkestracije u Microsoft Agent Frameworku. Ključna
ideja evaluacije jest da se **svaki krug rada agenta trajno pohranjuje na strani poslužitelja** i prepoznaje pomoću
`response_id`. Te ID-ove prosljeđujemo evaluacijskoj usluzi.

---

## Tijek evaluacije, korak po korak

[`agent-evals.py`](../../../lesson-3-agent-evals/agent-evals.py) implementira tijek rada od šest koraka. Evo što svaki korak radi
i zašto.

### 1. korak — Pokrenite tijek rada i pratite ID-ove odgovora

Uzorak prosljeđuje `store=True` u zadanim opcijama svakog agenta i pokreće `workflow.run(query, stream=True)`. Za svakog agenta bilježi svaki zaseban `AgentResponseUpdate.response_id`. ID odgovora identificira jedan pohranjeni odgovor modela, a ne cijeli razgovor. Trajno pohranjeni odgovori sirovi su
materijal za evaluaciju — ocjenjujete *stvarne* odgovore nalik onima iz produkcije, a ne ponovno generirane
odgovore.

### 2. korak — Sažmite zabilježene podatke

Kratki sažetak prikazuje koliko je odgovora proizveo svaki agent, pa možete potvrditi da je tijek rada
doista aktivirao agente koje namjeravate ocijeniti.

### 3. korak — Dohvatite završne odgovore

Završni `response_id` odgovor svakog agenta dohvaća se putem klijenta
kompatibilnog s OpenAI-jem u projektu (`project_client.get_openai_client().responses.retrieve(...)`) kako biste mogli pregledati
tekst koji će se ocjenjivati.

### 4. korak — Izradite evaluaciju

Evaluacija se izrađuje pomoću četiri **ugrađena evaluatora u Foundryju**:

| Evaluator | `evaluator_name` | Što mjeri |
|-----------|------------------|------------------|
| Relevantnost | `builtin.relevance` | Odgovara li odgovor na zahtjev korisnika? |
| Utemeljenost | `builtin.groundedness` | Temelji li se odgovor na dohvaćenim/podacima alata (ili je riječ o halucinaciji?)? |
| Točnost poziva alata | `builtin.tool_call_accuracy` | Jesu li pozvani pravi alati s pravim argumentima? |
| Iskorištavanje izlaza alata | `builtin.tool_output_utilization` | Je li agent doista upotrijebio rezultate alata u svom odgovoru? |

Svaki evaluator inicijalizira se implementacijom navedenom u `AZURE_AI_MODEL_DEPLOYMENT_NAME`.

> **Zašto baš ova četiri?** Relevantnost i utemeljenost mjere *kvalitetu odgovora*; a dva evaluatora alata mjere
> ponašanje *agenata* — ono što tradicionalne metrike NLP-a u potpunosti propuštaju. U sustavu koji upotrebljava alate i ima više agenata
> upravo se u metrikama alata često kriju stvarna nazadovanja.

### 5. korak — Pokrenite evaluaciju

Zabilježeni `response_id`odgovori prosljeđuju se `evals.runs.create(...)` kao izvor podataka. Usluga
ponovno obrađuje svaki pohranjeni odgovor pomoću svakog evaluatora.

### 6. korak — Pratite i pročitajte rezultate

Po završetku uzorak ispisuje broj rezultata i
**`report_url`** — izravnu poveznicu na portal Foundry na kojem možete pregledati ocjene po metrici,
broj prolazaka/i neuspjeha te pojedinačne ocijenjene odgovore. Neuspjelo ili otkazano pokretanje izaziva pogrešku. Uzorak prestaje provjeravati nakon 15 minuta; time se pokretanje u oblaku **ne** otkazuje. Upotrijebite ispisani ID da biste provjerili portal.

---

## Pokrenite ga

```bash
python lesson-3-agent-evals/agent-evals.py
```

Prema zadanim postavkama evaluira se prvi ogledni upit
(`"I'm new here! Has anyone worked at Microsoft here?"`). U
su uključena još dva ogledna upita za učenje i programiranje `run_evaluation_workflow()` — promijenite varijablu `query` da biste isprobali scenarije usmjeravanja
koji u jednom pokretanju aktiviraju više agenata.

Očekivani tijek u konzoli:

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

## Opažljivost i praćenje

Evaluacije vam govore *koliko su dobri* bili odgovori; **opažljivost** vam govori *što se dogodilo*
da bi nastali. Skripta za evaluaciju upotrebljava pohranjene ID-ove odgovora i ne omogućuje praćenje niti zahtijeva resurs Application Insights. Da biste ga uključili, povežite Application Insights s projektom, instalirajte neobavezni izvoznik u virtualno okruženje i jednom ga omogućite u `create_agents`, odmah nakon izrade `triage_client`:

```bash
python -m pip install "azure-monitor-opentelemetry>=1.8.10,<2"
```

```python
await triage_client.configure_azure_monitor(enable_sensitive_data=False)
```

Praćenjem istražite lošu ocjenu: primjerice, je li agent za zaposlenike uopće pozvao pretraživanje datoteka? Za stvarne podatke zaposlenika isključite bilježenje osjetljivog sadržaja. Unos i zadržavanje telemetrijskih podataka mogu se naplaćivati.

---

## Od „radi” do „dobar”: kako ovo primijeniti u praksi

- **Kontrolna točka prije izdanja.** Pokrenite evaluacije na fiksnom skupu reprezentativnih upita prije
  promicanja novog upita ili modela. Usporedite ocjene s prethodnom verzijom — pad smatrajte
  nazadovanjem.
- **Noćni pokazatelj kvalitete.** Zakažite evaluaciju da biste otkrili odstupanja uzrokovana promjenama podataka ili
  ovisnosti.
- **Kombinirajte s testovima osnovne funkcionalnosti.** Pokrenite [test osnovne funkcionalnosti iz Lekcije 4](../lesson-4-agentdeployment/README.md#smoke-testing-the-hosted-agent-ci-gate)
  na implementiranoj krajnjoj točki. Za dublju provjeru kvalitete upotrebljavajte evaluacije prema rasporedu ili prije izdanja; u ovom se tečaju nijedna provjera uživo ne pokreće automatski pri svakom spajanju promjena.

---

## Napomena o kompatibilnosti SDK-a

Uzorak upotrebljava klijent OpenAI-ja ograničen na projekt i [ugovor za evaluaciju pohranjenih odgovora](https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/cloud-evaluation-deployed-interactions). Pri praćenju vodiča zadržite fiksirane ovisnosti tečaja. Ako metrika specifična za alat nema ocjenu, provjerite je li taj odgovor doista sadržavao poziv alata ili njegov izlaz; odgovor koji sadrži samo predaju zadatka nije potpun odgovor.

Biblioteka klijenta OpenAI-ja može prikazati upozorenje o zastarijevanju za OpenAI Evals API. Ovaj uzorak poziva **krajnju točku vašeg projekta u Foundryju**, a ne `api.openai.com`; za ugovor usluge Azure upotrijebite gornji vodič za Microsoft Foundry.

---

## Što dalje

Evaluacija ne završava pokretanjem. [Lekcija 12](../lesson-12-production-monitoring/README.md) ocjenjuje aktivni promet kontinuiranom evaluacijom, [Lekcija 9](../lesson-9-agent-optimizer/README.md) upotrebljava skup podataka za evaluaciju kako bi automatski poboljšala agenta (pretpregled), a [Lekcija 13](../lesson-13-agent-cicd/README.md) pretvara evaluacije i testove osnovne funkcionalnosti u kontrolne točke zahtjeva za povlačenje.

---

## Resursi

- [Evaluacija generativnih modela i aplikacija umjetne inteligencije (Microsoft Learn)](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/evaluation-approach-gen-ai)
- [Ugrađeni evaluatori za generativnu umjetnu inteligenciju](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/evaluation-evaluators/agent-evaluators)
- [Opažljivost u Microsoft Foundryju](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/observability)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [Orkestracija predaje zadataka agenata](https://learn.microsoft.com/en-us/agent-framework/workflows/orchestrations/handoff)
- [Pregled usluge Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Agenti s upitima u Foundry Agent Serviceu](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Upotreba okruženja Microsoft Copilot harness s agentima s upitima (pretpregled)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Najava Microsoft Copilot harness i otpornost hostiranih agenata](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agenti koje pokreće Microsoft Copilot harness u Copilot Studiju](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Usporedba deklarativnih agenata i agenata s prilagođenim mehanizmom za Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integracija okvira Microsoft Agent Framework s uslugom Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Pregled praćenja agenata i razmatranja troškova](https://learn.microsoft.com/en-us/azure/foundry/observability/concepts/trace-agent-concept)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Napomena**:
Ovaj dokument je preveden korištenjem AI prevoditeljskog servisa [Co-op Translator](https://github.com/Azure/co-op-translator). Iako težimo točnosti, imajte na umu da automatski prijevodi mogu sadržavati greške ili netočnosti. Izvorni dokument na izvornom jeziku treba smatrati autoritativnim izvorom. Za važne informacije preporuča se profesionalni ljudski prijevod. Nismo odgovorni za bilo kakva nesporazumevanja ili pogrešne interpretacije koje proizlaze iz korištenja ovog prijevoda.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->