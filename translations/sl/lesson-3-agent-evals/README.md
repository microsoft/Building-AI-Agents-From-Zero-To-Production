# 3. lekcija: vrednotenje agentov z Microsoft Foundry

Dobrodošli v tretji lekciji tečaja **"Gradnja agentov umetne inteligence od začetka do produkcije"** tečaja!

V [2. lekciji](../lesson-2-agent-development/README.md) ste zgradili agente. V tej lekciji se boste
naučili odgovoriti na precej težje vprašanje: **Ali so sploh dobri?** Objaviti agenta, ki
deluje, je preprosto; ugotoviti, ali pravilno usmerja zahteve, se opira na vaše podatke in uporablja svoja
orodja, kot je treba, pa je tisto, kar loči predstavitev od produkcijskega sistema.

V tej lekciji bomo obravnavali:

- Zakaj je vrednotenje agentov pomembno in kako se razlikuje od tradicionalnega testiranja
- Razliko med **opazljivostjo**, **preizkusi delovanja**, in **vrednotenji**
- Večagentni potek dela, ki ga bomo merili
- Vgrajene **evalvatorje Microsoft Foundry** (ustreznost, utemeljenost, pravilnost klicev orodij, izkoriščenost rezultatov orodij)
- Postopen pregled postopka vrednotenja v [`agent-evals.py`](../../../lesson-3-agent-evals/agent-evals.py)
- Kako ga zagnati in prebrati rezultate

---

## Zakaj vrednotiti agente?

Tradicionalni test enote preverja, ali `add(2, 2) == 4`. Agenti ne delujejo tako — isti
poziv lahko vsakič ustvari drugačno besedilo, orodja se lahko pokličejo v drugačnem vrstnem redu,
»pravilnost« pa je pogosto stvar stopnje in ne logične vrednosti. Natančnih nizov ne morete preverjati.

Namesto tega agente vrednotite glede na **razsežnosti kakovosti** z uporabo na modelih temelječih *evalvatorjev* (ki jim pravimo tudi
»LLM kot razsodnik«) ter determinističnih preverjanj uporabe orodij. Tako lahko ugotovite na primer:

- Ali je odgovor dejansko obravnaval vprašanje? (**ustreznost**)
- Ali podatki, pridobljeni z iskanjem, podpirajo odgovor ali si je agent kaj izmislil? (**utemeljenost**)
- Ali je agent poklical pravo orodje s pravimi argumenti? (**pravilnost klicev orodij**)
- Ali je agent dejansko uporabil vrnjeni rezultat orodja? (**izkoriščenost rezultatov orodij**)

### Tri dopolnjujoče se ravni kakovosti

To niso konkurenčne tehnike — produkcijski agent uporablja vse tri:

| Raven | Na katero vprašanje odgovarja | Strošek | Kdaj se izvaja | Obravnavano v |
|-------|--------------------|------|--------------|------------|
| **Opazljivost / sledenje** | *Kaj je agent počel, korak za korakom?* | Zbiranje in hramba telemetrije lahko povzročita stroške | Neprekinjeno v produkciji po konfiguraciji | Ta lekcija |
| **Preizkusi delovanja** | *Ali je agent dosegljiv in upošteva osnovni poziv?* | En ali več klicev modela v živo | V tem tečaju ročno po uvedbi | [4. lekcija](../lesson-4-agentdeployment/README.md#smoke-testing-the-hosted-agent-ci-gate) |
| **Vrednotenja** | *Kako **dobri** so odgovori?* | Počasnejša; obračunava se uporaba modela | Na zahtevo / ponoči / pred izdajo | Ta lekcija |

Preizkusi delovanja odgovarjajo na vprašanje »ali se je pokvarilo?«; vrednotenja pa na vprašanje »ali je dobro?«. Potrebujete oboje.

---

## Predpogoji

1. Opravljena [2. lekcija](../lesson-2-agent-development/README.md) (agenti + vektorska shramba).
2. Projekt **Microsoft Foundry** z vlogo **Uporabnik Foundry** in uvedbo klepetalnega modela za razsojanje. Preverite [predpogoje za vrednotenje v oblaku](https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/cloud-evaluation#prerequisites).
3. **Azure CLI** prijavljen: `az login`.
4. **Python 3.12+** in aktivirano navidezno okolje iz 2. lekcije. V korenski mapi repozitorija:

   ```bash
   python -m pip install -r requirements.txt
   ```

5. Znova uporabite spremenljivke iz korenske mape repozitorija `.env`:

   | Spremenljivka | Namen |
   |----------|---------|
   | `FOUNDRY_PROJECT_ENDPOINT` | Končna točka vašega projekta Foundry (`https://<account>.services.ai.azure.com/api/projects/<project>`). Agenti jo berejo iz `FoundryChatClient` **in** pomožna funkcija za vrednotenje. |
   | `FOUNDRY_MODEL` | Uvedba modela, na katerem **agenti** delujejo (npr. `gpt-5.1`). |
   | `FOUNDRY_CODING_MODEL` | Uvedba za zahteve glede programiranja (je privzeta vrednost `gpt-5-codex`). |
   | `VECTOR_STORE_ID` | Vektorska shramba imenika zaposlenih, ustvarjena v 2. lekciji |
   | `AZURE_AI_MODEL_DEPLOYMENT_NAME` | Uvedba modela, ki ga uporabljajo **evalvatorji** (je privzeta vrednost `FOUNDRY_MODEL`, nato `gpt-5.1`) |

> Evalvatorje poganja model, zato `AZURE_AI_MODEL_DEPLOYMENT_NAME`
> določa, katera uvedba bo izvajala vrednotenje — ni nujno, da gre za isti model, kot ga uporabljajo vaši
> agenti.

---

## Potek dela, ki ga vrednotimo

Če želite nekaj ovrednotiti, morate to najprej zagnati. V tej lekciji ponovno uporabimo **potek dela za uvajanje razvijalcev**
z več agenti: koordinator za **triažo** preda nalogo trem specialistom.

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

Potek dela je zgrajen z orkestracijo **predaje** v Microsoft Agent Framework. Ključna
ideja pri vrednotenju je, da **se vsak obrat agenta shrani na strani strežnika** in dobi identifikator
`response_id`. Te identifikatorje posredujemo storitvi za vrednotenje.

---

## Postopek vrednotenja po korakih

[`agent-evals.py`](../../../lesson-3-agent-evals/agent-evals.py) izvede šeststopenjski postopek. Tukaj je opis posameznih korakov
in njihovega namena.

### 1. korak — Zaženite potek dela in spremljajte ID-je odgovorov

Primer posreduje `store=True` v privzetih možnostih vsakega agenta in zažene `workflow.run(query, stream=True)`. Za vsakega agenta zabeleži vse različne `AgentResponseUpdate.response_id`. ID odgovora označuje en shranjen odgovor modela, ne celotnega pogovora. Shranjeni odgovori so surovo
gradivo za vrednotenje — ocenjujete *resnične* odgovore, oblikovane kot v produkciji, ne na novo ustvarjenih
odgovorov.

### 2. korak — Povzemite zajete podatke

Kratek povzetek izpiše, koliko odgovorov je ustvaril posamezen agent, da lahko preverite, ali je potek dela
dejansko vključil agente, ki jih nameravate oceniti.

### 3. korak — Pridobite končne odgovore

zadnji odgovor vsakega agenta se pridobi prek odjemalca projekta, združljivega z OpenAI `response_id` združljivega z OpenAI
odjemalca (`project_client.get_openai_client().responses.retrieve(...)`) in si tako lahko ogledate predogled
besedila, ki bo ocenjeno.

### 4. korak — Ustvarite vrednotenje

Vrednotenje se ustvari s štirimi **vgrajenimi evalvatorji Foundry**:

| Evalvator | `evaluator_name` | Kaj meri |
|-----------|------------------|------------------|
| Ustreznost | `builtin.relevance` | Ali se odgovor nanaša na uporabnikovo zahtevo? |
| Utemeljenost | `builtin.groundedness` | Ali pridobljeni podatki/iz orodij (podpirajo odgovor, ki si ni ničesar izmislil)? |
| Pravilnost klicev orodij | `builtin.tool_call_accuracy` | Ali so bila poklicana prava orodja s pravimi argumenti? |
| Izkoriščenost rezultatov orodij | `builtin.tool_output_utilization` | Ali je agent v odgovoru dejansko uporabil rezultate orodij? |

Vsak evalvator se inicializira z uvedbo, določeno v `AZURE_AI_MODEL_DEPLOYMENT_NAME`.

> **Zakaj ravno ti štirje?** Ustreznost in utemeljenost merita *kakovost odgovora*; evalvatorja za orodja pa merita
> vedenje agentov *z uporabo orodij* — vidik, ki ga tradicionalne metrike NLP povsem spregledajo. Pri sistemu, ki uporablja
> orodja in več agentov, se pravi regresijski problemi pogosto skrivajo prav v metrikah orodij.

### 5. korak — Zaženite vrednotenje

Zajeti `response_id`i se posredujejo kot vir podatkov za `evals.runs.create(...)` . Storitev
znova predvaja vsak shranjeni odgovor skozi vse evalvatorje.

### 6. korak — Spremljajte in preberite rezultate

Ko je postopek končan, primer izpiše število rezultatov in
**`report_url`** — neposredno povezavo do portala Foundry, kjer si lahko ogledate ocene posameznih metrik,
uspešne/in neuspešne primere ter posamezne ocenjene odgovore. Če se izvajanje ne uspešno konča ali je preklicano, se sproži napaka. Primer preneha preverjati stanje po 15 minutah; s tem izvajanja **ne** prekliče v oblaku. Za preverjanje v portalu uporabite izpisani ID.

---

## Zaženite ga

```bash
python lesson-3-agent-evals/agent-evals.py
```

Privzeto ovrednoti prvi vzorčni poziv
(`"I'm new here! Has anyone worked at Microsoft here?"`). Vključena sta še dva vzorčna poziva za učenje in programiranje
v `run_evaluation_workflow()` — zamenjajte spremenljivko `query` in preizkusite scenarije usmerjanja
ki v enem izvajanju vključijo več agentov.

Pričakovan potek v konzoli:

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

## Opazljivost in sledenje

Vrednotenja povedo, *kako dobri* so bili odgovori; **opazljivost** pa pove, *kaj se je zgodilo*
pri njihovem ustvarjanju. Skript za vrednotenje uporablja shranjene ID-je odgovorov; ne vklopi sledenja in ne potrebuje vira Application Insights. Če želite to možnost uporabiti, povežite Application Insights s projektom, namestite izbirni izvoznik v navidezno okolje in jo enkrat omogočite v `create_agents`, takoj po ustvarjanju `triage_client`:

```bash
python -m pip install "azure-monitor-opentelemetry>=1.8.10,<2"
```

```python
await triage_client.configure_azure_monitor(enable_sensitive_data=False)
```

S sledenjem raziščite slabo oceno: ali je na primer agent za zaposlene sploh poklical iskanje po datotekah? Pri resničnih podatkih o zaposlenih izklopite beleženje občutljive vsebine. Zbiranje in hramba telemetrije lahko povzročita stroške.

---

## Od »deluje« do »je dobro«: praktična uporaba

- **Merilo pred izdajo.** Preden uvedete nov poziv ali model, zaženite vrednotenja na nespremenljivem naboru reprezentativnih poizvedb
  in primerjajte ocene s prejšnjo različico — padec obravnavajte kot
  regresijo.
- **Nočni kazalnik kakovosti.** Načrtujte vrednotenje, da zaznate odstopanja zaradi sprememb podatkov ali
  odvisnosti.
- **Kombinirajte s preizkusi delovanja.** Zaženite [preizkus delovanja iz 4. lekcije](../lesson-4-agentdeployment/README.md#smoke-testing-the-hosted-agent-ci-gate)
  na uvedeni končni točki. Za poglobljeno preverjanje kakovosti uporabite vrednotenja po urniku ali pred izdajo; v tem tečaju se nobeno od obeh preverjanj v živo ne izvaja samodejno ob vsakem združevanju sprememb.

---

## Opomba o združljivosti SDK-ja

Primer uporablja odjemalca OpenAI, vezanega na projekt, in pogodbo za vrednotenje [shranjenih odgovorov](https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/cloud-evaluation-deployed-interactions). Pri sledenju navodilom ohranite zaklenjene odvisnosti tečaja. Če metrika za določeno orodje nima ocene, preverite, ali je odgovor dejansko vseboval klic orodja ali njegov rezultat; odgovor, ki vsebuje samo predajo, ni popoln odgovor.

Knjižnica odjemalca OpenAI lahko izpiše opozorilo o opuščanju API-ja Evals podjetja OpenAI. Ta primer kliče **končno točko vašega projekta Foundry**, in ne `api.openai.com`; za pogodbo storitve Azure uporabite zgornji vodnik za Microsoft Foundry.

---

## Kam naprej

Vrednotenje se ob uvedbi ne konča. [12. lekcija](../lesson-12-production-monitoring/README.md) ocenjuje promet v živo z neprekinjenim vrednotenjem, [9. lekcija](../lesson-9-agent-optimizer/README.md) pa uporablja nabor podatkov za vrednotenje za samodejno izboljšanje agenta v (predogledu), medtem ko [13. lekcija](../lesson-13-agent-cicd/README.md) spremeni vrednotenja in preizkuse delovanja v merila za zahteve za združitev.

---

## Viri

- [Vrednotenje generativnih modelov in aplikacij umetne inteligence (Microsoft Learn)](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/evaluation-approach-gen-ai)
- [Vgrajeni evalvatorji za generativno umetno inteligenco](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/evaluation-evaluators/agent-evaluators)
- [Opazljivost v Microsoft Foundry](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/observability)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [Orkestracija predaje agentov](https://learn.microsoft.com/en-us/agent-framework/workflows/orchestrations/handoff)
- [Pregled storitve Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Pozivni agenti v storitvi Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Uporaba ogrodja Microsoft Copilot s pozivnimi agenti (predogled)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Obvestilo o ogrodju Microsoft Copilot in odpornosti gostovanih agentov](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agenti, ki jih poganja ogrodje Microsoft Copilot v Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Primerjava deklarativnih agentov in agentov po meri za Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integracija Microsoft Agent Framework s storitvijo Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Pregled sledenja agentom in premisleki glede stroškov](https://learn.microsoft.com/en-us/azure/foundry/observability/concepts/trace-agent-concept)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Omejitev odgovornosti**:
Ta dokument je bil preveden z uporabo AI prevajalske storitve [Co-op Translator](https://github.com/Azure/co-op-translator). Čeprav si prizadevamo za natančnost, vas prosimo, da upoštevate, da avtomatizirani prevodi lahko vsebujejo napake ali netočnosti. Izvirni dokument v njegovem izvirnem jeziku je treba obravnavati kot avtoritativni vir. Za kritične informacije je priporočljiv strokovni človeški prevod. Ne odgovarjamo za morebitna nesporazume ali napačne interpretacije, ki izhajajo iz uporabe tega prevoda.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->