# Lekcija 3: Evaluacije agenata uz Microsoft Foundry

Dobro došli na treću lekciju tečaja **"Izgradnja AI agenata od nule do produkcije"** tečaja!

U [lekciji 2](../lesson-2-agent-development/README.md) izradili ste agente. U ovoj ćete lekciji
naučiti odgovoriti na mnogo teže pitanje: **jesu li uopće dobri?** Lako je objaviti agenta koji
radi; znati usmjerava li pravilno, oslanja li se na vaše podatke i upotrebljava li svoje
alate na odgovarajući način ono je što razlikuje demonstraciju od produkcijskog sustava.

U ovoj ćemo lekciji obraditi:

- Zašto je evaluacija agenata važna i po čemu se razlikuje od tradicionalnog testiranja
- Razliku između **opažljivosti**, **brzih testova**, i **evaluacija**
- Tijek rada s više agenata koji ćemo mjeriti
- Ugrađene **evaluatore usluge Microsoft Foundry** (relevantnost, utemeljenost, točnost poziva alata, iskorištenost izlaza alata)
- Postupni prikaz cjevovoda evaluacije u [`agent-evals.py`](../../../lesson-3-agent-evals/agent-evals.py)
- Kako ga pokrenuti i protumačiti rezultate

---

## Zašto evaluirati agente?

Tradicionalni jedinični test provjerava je li `add(2, 2) == 4`. Agenti ne funkcioniraju tako — isti
upit može svaki put proizvesti drukčije formuliran odgovor, alati se mogu pozivati različitim redoslijedom, a
„točno” je često stvar stupnja, a ne Booleove vrijednosti. Ne možete provjeravati podudaranje točnih nizova znakova.

Umjesto toga, agente procjenjujete prema **dimenzijama kvalitete** pomoću evaluatora temeljenih na *modelima* (koji se nazivaju i
„LLM kao sudac”) uz determinističke provjere upotrebe alata. To vam govori, primjerice:

- Je li odgovor doista odgovorio na pitanje? (**relevantnost**)
- Podržavaju li odgovor dohvaćeni podaci ili je agent halucinirao? (**utemeljenost**)
- Je li agent pozvao pravi alat s ispravnim argumentima? (**točnost poziva alata**)
- Je li agent doista upotrijebio ono što je alat vratio? (**iskorištenost izlaza alata**)

### Tri komplementarne razine kvalitete

Ovo nisu konkurentske tehnike — produkcijski agent upotrebljava sve tri:

| Razina | Pitanje na koje odgovara | Trošak | Kada se izvodi | Obrađeno u |
|-------|--------------------|------|--------------|------------|
| **Opažljivost / i praćenje** | *Što je agent učinio, korak po korak?* | Unos i zadržavanje telemetrijskih podataka mogu se naplaćivati | Kontinuirano u produkciji, nakon konfiguracije | Ova lekcija |
| **Brzi testovi** | *Može li se agent dohvatiti i slijedi li osnovni upit?* | Jedan ili više poziva aktivnog modela | Ručno nakon implementacije u ovom tečaju | [Lekcija 4](../lesson-4-agentdeployment/README.md#smoke-testing-the-hosted-agent-ci-gate) |
| **Evaluacije** | *Koliko su **dobri** odgovori?* | Sporije, naplaćuje se prema upotrebi modela | Na zahtjev / noću / prije izdanja | Ova lekcija |

Brzi testovi odgovaraju na pitanje „je li se pokvarilo?”, a evaluacije na pitanje „je li dobro?”. Potrebno vam je oboje.

---

## Preduvjeti

1. Dovršena [lekcija 2](../lesson-2-agent-development/README.md) (agenti + vektorska pohrana).
2. Projekt **Microsoft Foundry** s dodijeljenom ulogom **Korisnik usluge Foundry** i implementiranim modelom za suca. Provjerite [preduvjete za evaluaciju u oblaku](https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/cloud-evaluation#prerequisites).
3. **Azure CLI** autentificiran: `az login`.
4. **Python 3.12+** i aktivirano virtualno okruženje iz lekcije 2. Iz korijena repozitorija:

   ```bash
   python -m pip install -r requirements.txt
   ```

5. Ponovno upotrijebite varijable iz korijena repozitorija `.env`:

   | Varijabla | Namjena |
   |----------|---------|
   | `FOUNDRY_PROJECT_ENDPOINT` | Krajnja točka vašeg projekta Foundry (`https://<account>.services.ai.azure.com/api/projects/<project>`). Čitaju ga agenti `FoundryChatClient` **i** pomoćnik za evaluaciju. |
   | `FOUNDRY_MODEL` | Implementacija modela na kojoj se **agenti** izvode (npr. `gpt-5.1`). |
   | `FOUNDRY_CODING_MODEL` | Implementacija za zahtjeve kodiranja (zadana je na `gpt-5-codex`). |
   | `VECTOR_STORE_ID` | Vektorska pohrana imenika zaposlenika, izrađena u lekciji 2 |
   | `AZURE_AI_MODEL_DEPLOYMENT_NAME` | Implementacija modela koju upotrebljavaju **evaluatori** (zadana je na `FOUNDRY_MODEL`, a zatim `gpt-5.1`) |

> I sami se evaluatori pokreću pomoću modela, pa `AZURE_AI_MODEL_DEPLOYMENT_NAME`
> određuje koja se implementacija upotrebljava za procjenjivanje — ne mora biti riječ o istom modelu koji upotrebljavaju vaši
> agenti.

---

## Tijek rada koji evaluiramo

Da biste nešto evaluirali, prvo to morate pokrenuti. U ovoj se lekciji ponovno upotrebljava tijek rada **Developer Onboarding**
s više agenata: koordinator za **trijažu** predaje zadatke trima stručnjacima.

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

Tijek rada izrađen je pomoću **predaje kontrole** u orkestraciji Microsoft Agent Frameworka. Ključna
ideja evaluacije jest da **svaki potez agenta bude pohranjen na poslužiteljskoj strani** i identificiran pomoću
`response_id`. Te ID-ove prosljeđujemo servisu za evaluaciju.

---

## Cjevovod evaluacije, korak po korak

[`agent-evals.py`](../../../lesson-3-agent-evals/agent-evals.py) implementira cjevovod od šest koraka. Evo što svaki korak radi
i zašto.

### 1. korak — Pokrenite tijek rada i pratite ID-ove odgovora

Primjer prosljeđuje `store=True` u zadanim mogućnostima svakog agenta i pokreće `workflow.run(query, stream=True)`. Za svakog agenta bilježi svaki jedinstveni `AgentResponseUpdate.response_id`. ID odgovora identificira jedan pohranjeni odgovor modela, a ne cijeli razgovor. Pohranjeni odgovori predstavljaju sirovi
materijal za evaluaciju — ocjenjujete *stvarne* odgovore oblikovane kao u produkciji, a ne ponovno generirane
odgovore.

### 2. korak — Sažmite prikupljene podatke

U kratkom se sažetku ispisuje koliko je odgovora proizveo svaki agent kako biste mogli potvrditi da je tijek rada
doista aktivirao agente koje namjeravate ocjenjivati.

### 3. korak — Dohvatite završne odgovore

Posljednji odgovor svakog agenta `response_id` dohvaća se putem klijenta projekta kompatibilnog s OpenAI
API-jem (`project_client.get_openai_client().responses.retrieve(...)`) kako biste mogli pregledati
tekst koji će se ocjenjivati.

### 4. korak — Izradite evaluaciju

Evaluacija se izrađuje s pomoću četiri **ugrađena evaluatora usluge Foundry**:

| Evaluator | `evaluator_name` | Što mjeri |
|-----------|------------------|------------------|
| Relevantnost | `builtin.relevance` | Odgovara li odgovor na korisnikov zahtjev? |
| Utemeljenost | `builtin.groundedness` | Podržavaju li odgovor dohvaćeni/podaci alata (i nije li haluciniran?)? |
| Točnost poziva alata | `builtin.tool_call_accuracy` | Jesu li pozvani pravi alati s ispravnim argumentima? |
| Iskorištenost izlaza alata | `builtin.tool_output_utilization` | Je li agent doista upotrijebio rezultate alata u svom odgovoru? |

Svaki se evaluator inicijalizira implementacijom navedenom u `AZURE_AI_MODEL_DEPLOYMENT_NAME`.

> **Zašto baš ova četiri evaluatora?** Relevantnost i utemeljenost mjere *kvalitetu odgovora*; Dva evaluatora alata mjere
> ponašanje *agenata* — ono što tradicionalne metrike NLP-a posve propuštaju. U sustavu koji upotrebljava alate i uključuje više agenata
> metrike alata često su mjesto na kojem se kriju stvarna nazadovanja.

### 5. korak — Pokrenite evaluaciju

Prikupljeni `response_id`ID-ovi prosljeđuju se u `evals.runs.create(...)` kao izvor podataka. Servis
ponovno obrađuje svaki pohranjeni odgovor kroz svaki evaluator.

### 6. korak — Pratite i pregledajte rezultate

Po završetku primjer ispisuje broj rezultata i
**`report_url`** — izravnu poveznicu na portal Foundry na kojem možete pregledati rezultate po pojedinim metrikama,
broj prolazaka/i neuspjeha te pojedinačne ocijenjene odgovore. Neuspješno ili otkazano pokretanje izaziva pogrešku. Primjer prekida provjeru statusa nakon 15 minuta; time se **ne** otkazuje pokretanje u oblaku. Za provjeru na portalu upotrijebite ispisani ID.

---

## Pokrenite ga

```bash
python lesson-3-agent-evals/agent-evals.py
```

Prema zadanim postavkama evaluira se prvi primjer upita
(`"I'm new here! Has anyone worked at Microsoft here?"`). Uključena su još dva ogledna upita za učenje i kodiranje
u `run_evaluation_workflow()` — zamijenite varijablu `query` kako biste isprobali scenarije usmjeravanja
koji aktiviraju više agenata u jednom pokretanju.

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

Evaluacije vam govore *koliko su dobri* bili odgovori; **opažljivost** govori vam *što se dogodilo*
da bi nastali. Skripta za evaluaciju upotrebljava pohranjene ID-ove odgovora te ne omogućuje praćenje niti zahtijeva resurs Application Insights. Da biste ga uključili, povežite Application Insights s projektom, instalirajte neobavezni izvoznik u virtualno okruženje i omogućite ga jednom u `create_agents`, odmah nakon izrade `triage_client`:

```bash
python -m pip install "azure-monitor-opentelemetry>=1.8.10,<2"
```

```python
await triage_client.configure_azure_monitor(enable_sensitive_data=False)
```

Praćenjem istražite lošu ocjenu: primjerice, je li agent za zaposlenike uopće pozvao pretraživanje datoteka? Isključite bilježenje osjetljivog sadržaja pri radu sa stvarnim podacima zaposlenika. Unos i zadržavanje telemetrijskih podataka mogu se naplaćivati.

---

## Od „pokretanja” do „kvalitete”: kako ovo primijeniti u praksi

- **Uvjet prije izdanja.** Pokrenite evaluacije nad fiksnim skupom reprezentativnih upita prije
  promicanja novog upita ili modela. Usporedite rezultate s prethodnom verzijom — pad tretirajte kao
  nazadovanje.
- **Noćni pokazatelj kvalitete.** Zakažite evaluaciju da biste otkrili odstupanja uzrokovana promjenama podataka ili
  ovisnosti.
- **Uparite s brzim testovima.** Pokrenite [brzi test iz lekcije 4](../lesson-4-agentdeployment/README.md#smoke-testing-the-hosted-agent-ci-gate)
  nad implementiranom krajnjom točkom. Za dublju provjeru kvalitete upotrebljavajte evaluacije prema rasporedu ili prije izdanja; u ovom se tečaju nijedna od tih provjera uživo ne pokreće automatski pri svakom spajanju promjena.

---

## Napomena o kompatibilnosti SDK-a

Primjer upotrebljava klijent OpenAI vezan uz projekt i [ugovor za evaluaciju pohranjenih odgovora](https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/cloud-evaluation-deployed-interactions). Pri praćenju postupka zadržite ovisnosti zaključane na verzije navedene u tečaju. Ako metrika specifična za alat nema rezultat, provjerite je li taj odgovor doista sadržavao poziv alata ili njegov izlaz; odgovor koji sadrži samo predaju kontrole nije potpun odgovor.

Biblioteka klijenta OpenAI može prikazati upozorenje o zastarijevanju OpenAI-jeva API-ja Evals. Ovaj primjer poziva **krajnju točku vašeg projekta Foundry**, a ne `api.openai.com`; za ugovor usluge Azure pogledajte gornji vodič za Microsoft Foundry.

---

## Što dalje

Evaluacija ne završava pokretanjem u produkciji. [Lekcija 12](../lesson-12-production-monitoring/README.md) ocjenjuje promet uživo kontinuiranom evaluacijom, [lekcija 9](../lesson-9-agent-optimizer/README.md) upotrebljava skup podataka za evaluaciju radi automatskog poboljšanja agenta u (pretpregledu), a [lekcija 13](../lesson-13-agent-cicd/README.md) pretvara evaluacije i brze testove u uvjete za zahtjeve za povlačenje.

---

## Resursi

- [Evaluacija generativnih AI modela i aplikacija (Microsoft Learn)](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/evaluation-approach-gen-ai)
- [Ugrađeni evaluatori za generativnu umjetnu inteligenciju](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/evaluation-evaluators/agent-evaluators)
- [Opažljivost u usluzi Microsoft Foundry](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/observability)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [Orkestracija predaje kontrole agenata](https://learn.microsoft.com/en-us/agent-framework/workflows/orchestrations/handoff)
- [Pregled usluge Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Agenti s upitima u usluzi Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Upotreba okruženja Microsoft Copilot s agentima s upitima (pretpregled)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Najava okruženja Microsoft Copilot i otpornost agenata s hostingom](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agenti utemeljeni na okruženju Microsoft Copilot u usluzi Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Usporedba deklarativnih agenata i agenata s prilagođenim mehanizmom za Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integracija okvira Microsoft Agent Framework s uslugom Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Pregled praćenja agenata i razmatranja troškova](https://learn.microsoft.com/en-us/azure/foundry/observability/concepts/trace-agent-concept)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Napomena**:
Ovaj dokument je preveden korištenjem AI prevoditeljskog servisa [Co-op Translator](https://github.com/Azure/co-op-translator). Iako težimo točnosti, imajte na umu da automatski prijevodi mogu sadržavati greške ili netočnosti. Izvorni dokument na izvornom jeziku treba smatrati autoritativnim izvorom. Za važne informacije preporuča se profesionalni ljudski prijevod. Nismo odgovorni za bilo kakva nesporazumevanja ili pogrešne interpretacije koje proizlaze iz korištenja ovog prijevoda.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->