# Lekcija 3: vrednotenje agentov z Microsoft Foundry

Dobrodošli v tretji lekciji tečaja **"Izdelava agentov umetne inteligence od začetka do produkcije"** tečaja!

V [lekciji 2](../lesson-2-agent-development/README.md) ste izdelali agente. V tej lekciji se boste
naučili odgovoriti na veliko težje vprašanje: **ali so sploh dobri?** Pošiljanje agenta, ki
deluje, je preprosto; vedeti, ali pravilno usmerja zahteve, se opira na vaše podatke in pravilno uporablja svoja
orodja, pa je tisto, kar loči predstavitev od produkcijskega sistema.

V tej lekciji bomo obravnavali:

- Zakaj je vrednotenje agentov pomembno in kako se razlikuje od običajnega testiranja
- Razliko med **opazljivostjo**, **dimnimi testi**, in **vrednotenji**
- Večagentni potek dela, ki ga bomo merili
- Vgrajene **evalvatorje Microsoft Foundry** (ustreznost, utemeljenost, pravilnost klicev orodij, izkoriščenost rezultatov orodij)
- Postopen prikaz poteka vrednotenja v [`agent-evals.py`](../../../lesson-3-agent-evals/agent-evals.py)
- Kako ga zagnati in prebrati rezultate

---

## Zakaj vrednotiti agente?

Običajen enotski test preveri, ali `add(2, 2) == 4`. Agenti ne delujejo tako — isti
poziv lahko vsakič ustvari drugačno besedilo, orodja so lahko poklicana v različnem vrstnem redu,
»pravilnost« pa je pogosto stvar stopnje in ne logične vrednosti. Ne morete preverjati natančnih nizov.

Namesto tega agente vrednotite glede na **razsežnosti kakovosti** z uporabo modelskih *evalvatorjev* (ki jih imenujemo tudi
»LLM kot razsodnik«) ter determinističnih preverjanj uporabe orodij. Tako lahko ugotovite na primer:

- Ali je odgovor dejansko obravnaval vprašanje? (**ustreznost**)
- Ali pridobljeni podatki podpirajo odgovor ali si je agent kaj izmislil? (**utemeljenost**)
- Ali je agent poklical pravo orodje s pravimi argumenti? (**pravilnost klicev orodij**)
- Ali je agent dejansko uporabil vrnjene rezultate orodja? (**izkoriščenost rezultatov orodij**)

### Tri dopolnjujoče se ravni kakovosti

To niso konkurenčne tehnike — produkcijski agent uporablja vse tri:

| Raven | Vprašanje, na katero odgovarja | Strošek | Kdaj se izvaja | Obravnavano v |
|-------|--------------------|------|--------------|------------|
| **Opazljivost / sledenje** | *Kaj je agent naredil, korak za korakom?* | Zaužitje in hramba telemetrije lahko povzročita stroške | Neprekinjeno v produkciji, po konfiguraciji | Tej lekciji |
| **Dimni testi** | *Ali je agent dosegljiv in upošteva osnovni poziv?* | En ali več klicev modela v živo | V tem tečaju ročno po uvajanju | [Lekcija 4](../lesson-4-agentdeployment/README.md#smoke-testing-the-hosted-agent-ci-gate) |
| **Vrednotenja** | *Kako **dobri** so odgovori?* | Počasnejše, obračunavanje po uporabi modela | Na zahtevo / ponoči / pred izdajo | Tej lekciji |

Dimni testi odgovorijo na vprašanje »ali se je pokvarilo?«, vrednotenja pa na vprašanje »ali je dobro?«. Potrebujete oboje.

---

## Predpogoji

1. Dokončana [lekcija 2](../lesson-2-agent-development/README.md) (agenti in vektorska shramba).
2. Projekt **Microsoft Foundry** z vlogo **Uporabnik storitve Foundry** in uvedbo klepetalnega modela za razsojanje. Preverite [predpogoje za vrednotenje v oblaku](https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/cloud-evaluation#prerequisites).
3. **Azure CLI** prijavljen: `az login`.
4. **Python 3.12+** in aktivirano navidezno okolje iz lekcije 2. V korenu repozitorija:

   ```bash
   python -m pip install -r requirements.txt
   ```

5. Znova uporabite spremenljivke na ravni korena repozitorija `.env`:

   | Spremenljivka | Namen |
   |----------|---------|
   | `FOUNDRY_PROJECT_ENDPOINT` | Končna točka vašega projekta Foundry (`https://<account>.services.ai.azure.com/api/projects/<project>`). Preberejo jo agenti `FoundryChatClient` **in** pomožni program za vrednotenje. |
   | `FOUNDRY_MODEL` | Uvedba modela, na kateri se izvajajo **agenti** npr. (npr. `gpt-5.1`). |
   | `FOUNDRY_CODING_MODEL` | Uvedba za zahteve za pisanje kode (je privzeto nastavljena na `gpt-5-codex`). |
   | `VECTOR_STORE_ID` | Vektorska shramba imenika zaposlenih, ustvarjena v lekciji 2 |
   | `AZURE_AI_MODEL_DEPLOYMENT_NAME` | Uvedba modela, ki jo uporabljajo **evalvatorji** (je privzeto nastavljena na `FOUNDRY_MODEL`, nato `gpt-5.1`) |

> Evalvatorje poganja model, zato `AZURE_AI_MODEL_DEPLOYMENT_NAME`
> določa, katera uvedba bo razsojala — ni treba, da je to isti model, ki ga uporabljajo vaši
> agenti.

---

## Potek dela, ki ga vrednotimo

Če želite nekaj ovrednotiti, morate to najprej zagnati. V tej lekciji znova uporabimo **potek dela za uvajanje razvijalcev**
z več agenti: **koordinator za triažo** preda delo trem specialistom.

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
ideja pri vrednotenju je, da **se vsak obrat agenta shrani na strani strežnika** in ga določa
`response_id`. Te ID-je posredujemo storitvi za vrednotenje.

---

## Potek vrednotenja, korak za korakom

[`agent-evals.py`](../../../lesson-3-agent-evals/agent-evals.py) izvede šeststopenjski potek. Tukaj je opis posameznih korakov
in razlogov zanje.

### 1. korak — Zaženite potek dela in sledite ID-jem odgovorov

Primer posreduje `store=True` v privzetih možnostih vsakega agenta in zažene `workflow.run(query, stream=True)`. Za vsakega agenta zabeleži vsak enolični `AgentResponseUpdate.response_id`. ID odgovora označuje en shranjen odgovor modela, ne celotnega pogovora. Shranjeni odgovori so izvorno
gradivo za vrednotenje — ocenjujete *resnične* odgovore, podobne tistim iz produkcije, ne na novo ustvarjenih
odgovorov.

### 2. korak — Povzemite zajete podatke

Kratek povzetek izpiše, koliko odgovorov je ustvaril posamezen agent, da lahko preverite, ali je potek dela
dejansko uporabil agente, ki jih nameravate ocenjevati.

### 3. korak — Pridobite končne odgovore

Za vsakega agenta se zadnji `response_id` pridobi prek odjemalca projekta, združljivega z OpenAI
odjemalca (`project_client.get_openai_client().responses.retrieve(...)`) da si lahko ogledate predogled
besedila, ki bo ocenjeno.

### 4. korak — Ustvarite vrednotenje

Vrednotenje se ustvari s štirimi **vgrajenimi evalvatorji Foundry**:

| Evalvator | `evaluator_name` | Kaj meri |
|-----------|------------------|------------------|
| Ustreznost | `builtin.relevance` | Ali odgovor obravnava zahtevo uporabnika? |
| Utemeljenost | `builtin.groundedness` | Ali pridobljeni podatki podpirajo odgovor/iz orodja (in si ga agent ni izmislil)? |
| Pravilnost klicev orodij | `builtin.tool_call_accuracy` | Ali so bila poklicana prava orodja s pravimi argumenti? |
| Izkoriščenost rezultatov orodij | `builtin.tool_output_utilization` | Ali je agent v odgovoru dejansko uporabil rezultate orodja? |

Vsak evalvator se inicializira z uvedbo, navedeno v `AZURE_AI_MODEL_DEPLOYMENT_NAME`.

> **Zakaj ravno ti štirje?** Ustreznost in utemeljenost merita *kakovost odgovora*; evalvatorja orodij pa merita
> agentsko vedenje *— vidik, ki ga tradicionalne metrike NLP povsem spregledajo. Pri sistemu, ki* uporablja orodja in vključuje več agentov, se resnične regresije pogosto skrivajo v metrikah orodij.
> Pri sistemih z več agenti, ki uporabljajo orodja, se resnične regresije pogosto skrivajo v metrikah orodij.

### 5. korak — Zaženite vrednotenje

Zajeti `response_id`i se posredujejo kot vir podatkov `evals.runs.create(...)` . Storitev
znova predvaja vsak shranjeni odgovor skozi vsak evalvator.

### 6. korak — Spremljajte in preberite rezultate

Ko je vrednotenje končano, primer izpiše število rezultatov in
**`report_url`** — globoko povezavo do portala Foundry, kjer si lahko ogledate ocene za posamezne metrike,
število uspešnih/in neuspešnih primerov ter posamične ocenjene odgovore. Neuspešen ali preklican zagon sproži napako. Primer preneha preverjati stanje po 15 minutah; s tem **ne** prekliče zagona v oblaku. Za preverjanje portala uporabite izpisani ID.

---

## Zaženite ga

```bash
python lesson-3-agent-evals/agent-evals.py
```

Privzeto ovrednoti prvo vzorčno poizvedbo
(`"I'm new here! Has anyone worked at Microsoft here?"`). Vključeni sta še dve vzorčni poizvedbi za učenje in pisanje kode
v `run_evaluation_workflow()` — zamenjajte spremenljivko `query` in preizkusite scenarije usmerjanja
ki v enem zagonu uporabijo več agentov.

Pričakovani potek v konzoli:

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

Vrednotenja vam povedo, *kako dobri* so bili odgovori; **opazljivost** pa vam pove, *kaj se je zgodilo*
pred njihovim nastankom. Skript za vrednotenje uporablja shranjene ID-je odgovorov ter ne omogoča sledenja in ne potrebuje vira Application Insights. Če ga želite vključiti, povežite Application Insights s projektom, namestite izbirni izvoznik v navideznem okolju in ga enkrat omogočite v `create_agents`, takoj za ustvarjanjem `triage_client`:

```bash
python -m pip install "azure-monitor-opentelemetry>=1.8.10,<2"
```

```python
await triage_client.configure_azure_monitor(enable_sensitive_data=False)
```

S sledenjem raziščite slabo oceno: na primer, ali je agent za zaposlene sploh poklical iskanje po datotekah? Pri resničnih podatkih o zaposlenih pustite beleženje občutljive vsebine izklopljeno. Zaužitje in hramba telemetrije lahko povzročita stroške.

---

## Od »deluje« do »dobro«: kako to uporabiti v praksi

- **Kontrolna točka pred izdajo.** Pred uvedbo zaženite vrednotenja z nespremenljivim naborom reprezentativnih poizvedb
  novega poziva ali modela. Primerjajte ocene s prejšnjo različico — padec obravnavajte kot
  regresijo.
- **Nočni kazalnik kakovosti.** Načrtujte vrednotenje, da zaznate odstopanja zaradi sprememb podatkov ali
  odvisnosti.
- **Združite z dimnimi testi.** Zaženite [dimni test iz lekcije 4](../lesson-4-agentdeployment/README.md#smoke-testing-the-hosted-agent-ci-gate)
  za uvedeno končno točko. Za globlje preverjanje kakovosti uporabite načrtovana vrednotenja ali vrednotenja pred izdajo; v tem tečaju se nobeno preverjanje v živo ne izvede samodejno ob vsaki združitvi.

---

## Opomba o združljivosti SDK-ja

Primer uporablja odjemalca OpenAI za posamezen projekt in [pogodbo za vrednotenje shranjenih odgovorov](https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/cloud-evaluation-deployed-interactions). Pri sledenju prikazu uporabite zaklenjene odvisnosti tečaja. Če metrika, specifična za orodje, nima ocene, preverite, ali je odgovor dejansko vseboval klic orodja ali njegov rezultat; odgovor, ki vsebuje samo predajo, ni popoln odgovor.

Knjižnica odjemalca OpenAI lahko prikaže opozorilo o opuščanju API-ja Evals družbe OpenAI. Ta primer kliče **končno točko vašega projekta Foundry**, in ne `api.openai.com`; za pogodbo storitve Azure uporabite zgornji vodnik za Microsoft Foundry.

---

## Kam naprej

Vrednotenje se ne konča z uvedbo. [Lekcija 12](../lesson-12-production-monitoring/README.md) ocenjuje promet v živo z neprekinjenim vrednotenjem, [lekcija 9](../lesson-9-agent-optimizer/README.md) pa za samodejno izboljševanje agenta uporablja nabor podatkov za vrednotenje (v predogledu), medtem ko [lekcija 13](../lesson-13-agent-cicd/README.md) spremeni vrednotenja in dimne teste v kontrolne točke za zahteve za združitev.

---

## Viri

- [Vrednotenje generativnih modelov in aplikacij umetne inteligence (Microsoft Learn)](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/evaluation-approach-gen-ai)
- [Vgrajeni evalvatorji za generativno umetno inteligenco](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/evaluation-evaluators/agent-evaluators)
- [Opazljivost v Microsoft Foundry](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/observability)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [Orkestracija predaj med agenti](https://learn.microsoft.com/en-us/agent-framework/workflows/orchestrations/handoff)
- [Pregled storitve Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Pozivni agenti v Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Uporaba ogrodja Microsoft Copilot s pozivnimi agenti (predogled)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Napoved ogrodja Microsoft Copilot in odpornost gostovanih agentov](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agenti, ki jih poganja ogrodje Microsoft Copilot v Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Primerjava deklarativnih agentov in agentov po meri za Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integracija Microsoft Agent Framework s Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Pregled sledenja agentom in stroškovnih vidikov](https://learn.microsoft.com/en-us/azure/foundry/observability/concepts/trace-agent-concept)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Omejitev odgovornosti**:
Ta dokument je bil preveden z uporabo AI prevajalske storitve [Co-op Translator](https://github.com/Azure/co-op-translator). Čeprav si prizadevamo za natančnost, vas prosimo, da upoštevate, da avtomatizirani prevodi lahko vsebujejo napake ali netočnosti. Izvirni dokument v njegovem izvirnem jeziku je treba obravnavati kot avtoritativni vir. Za kritične informacije je priporočljiv strokovni človeški prevod. Ne odgovarjamo za morebitna nesporazume ali napačne interpretacije, ki izhajajo iz uporabe tega prevoda.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->