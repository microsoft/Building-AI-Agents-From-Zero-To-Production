# Lekcia 3: Hodnotenie agentov pomocou Microsoft Foundry

Vitajte na tretej lekcii kurzu **"Budovanie agentov AI od nuly po produkciu"** !!

V [lekcii 2](../lesson-2-agent-development/README.md) ste vytvorili agentov. V tejto lekcii sa
naučíte odpovedať na oveľa ťažšiu otázku: **sú vôbec dobrí?** Nasadiť agenta, ktorý
funguje, je jednoduché; vedieť, či správne smeruje požiadavky, opiera sa o vaše údaje a správne používa svoje
nástroje, je to, čo odlišuje ukážku od produkčného systému.

V tejto lekcii sa budeme venovať:

- Prečo je hodnotenie agentov dôležité a ako sa líši od tradičného testovania
- Rozdielu medzi **pozorovateľnosťou**, **dymovými testami**, a **hodnoteniami**
- Viacagentovému pracovnému postupu, ktorý budeme merať
- Vstavaným **hodnotiacim nástrojom Microsoft Foundry** (relevantnosť, zakotvenosť, presnosť volania nástrojov, využitie výstupov nástrojov)
- Podrobnému návodu na postup hodnotenia v [`agent-evals.py`](../../../lesson-3-agent-evals/agent-evals.py)
- Ako ho spustiť a čítať výsledky

---

## Prečo hodnotiť agentov?

Tradičný unit test overuje, či `add(2, 2) == 4`. Agenti takto nefungujú — ten istý
prompt môže pri každom spustení viesť k inej formulácii, nástroje sa môžu volať v inom poradí a
„správnosť“ je často otázkou miery, nie hodnotou typu pravda/nepravda. Nemôžete overovať presné reťazce.

Namiesto toho hodnotíte agentov podľa **dimenzí kvality** pomocou modelových *hodnotiacich nástrojov* (nazývaných aj
„LLM-as-a-judge“) a deterministických kontrol používania nástrojov. Vďaka tomu zistíte napríklad:

- Odpovedala odpoveď skutočne na otázku? (**relevantnosť**)
- Podporujú odpoveď získané údaje alebo si agent vymyslel informácie? (**zakotvenosť**)
- Zavolal agent správny nástroj so správnymi argumentmi? (**presnosť volania nástrojov**)
- Použil agent skutočne to, čo vrátil nástroj? (**využitie výstupov nástrojov**)

### Tri vzájomne sa dopĺňajúce vrstvy kvality

Tieto techniky si nekonkurujú — produkčný agent využíva všetky tri:

| Vrstva | Na akú otázku odpovedá | Náklady | Kedy sa spúšťa | Pokryté v |
|-------|--------------------|------|--------------|------------|
| **Pozorovateľnosť / trasovanie** | *Čo agent urobil, krok za krokom?* | Príjem telemetrie a jej uchovávanie môžu byť spoplatnené | Priebežne v produkcii po nakonfigurovaní | Táto lekcia |
| **Dymové testy** | *Je agent dostupný a dodržiava základný prompt??* | Jedno alebo viac volaní živého modelu | V tomto kurze manuálne po nasadení | [Lekcia 4](../lesson-4-agentdeployment/README.md#smoke-testing-the-hosted-agent-ci-gate) |
| **Hodnotenia** | *Nakoľko **dobré** sú odpovede?* | Pomalšie, náklady podľa využitia modelu | Na požiadanie / v noci / pred vydaním | Táto lekcia |

Dymové testy odpovedajú na otázku „pokazilo sa to?“; hodnotenia odpovedajú na otázku „je to dobré?“. Potrebujete oboje.

---

## Predpoklady

1. Dokončená [lekcia 2](../lesson-2-agent-development/README.md) (agenti + vektorové úložisko).
2. Projekt **Microsoft Foundry** s rolou **Používateľ Foundry** a nasadeným chatovacím modelom pre posudzovanie. Pozrite si [predpoklady cloudového hodnotenia](https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/cloud-evaluation#prerequisites).
3. **Azure CLI** s overeným prístupom: `az login`.
4. **Python 3.12+** a aktivované virtuálne prostredie z lekcie 2. V koreňovom adresári úložiska:

   ```bash
   python -m pip install -r requirements.txt
   ```

5. Znovu použite premenné `.env`:

   | Premenná | Účel |
   |----------|---------|
   | `FOUNDRY_PROJECT_ENDPOINT` | Koncový bod vášho projektu Foundry (`https://<account>.services.ai.azure.com/api/projects/<project>`). Čítajú ho agenti z `FoundryChatClient` **a** pomocná funkcia na hodnotenie. |
   | `FOUNDRY_MODEL` | Nasadenie modelu, na ktorom **agenti** bežia (napr. `gpt-5.1`). |
   | `FOUNDRY_CODING_MODEL` | Nasadenie pre požiadavky týkajúce sa programovania (predvolene používa `gpt-5-codex`). |
   | `VECTOR_STORE_ID` | Vektorové úložisko adresára zamestnancov vytvorené v lekcii 2 |
   | `AZURE_AI_MODEL_DEPLOYMENT_NAME` | Nasadenie modelu, ktoré používajú **hodnotiace nástroje** (predvolene používa `FOUNDRY_MODEL`, potom `gpt-5.1`) |

> Hodnotiace nástroje sú tiež poháňané modelom, takže `AZURE_AI_MODEL_DEPLOYMENT_NAME`
> určuje, ktoré nasadenie vykonáva posudzovanie — nemusí ísť o ten istý model, ktorý používajú vaši
> agenti.

---

## Pracovný postup, ktorý hodnotíme

Ak chcete niečo ohodnotiť, najprv to musíte spustiť. Táto lekcia opätovne používa viacagentový pracovný postup **Developer Onboarding**
: koordinátor **triedenia** odovzdáva úlohy trom špecialistom.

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

Pracovný postup je vytvorený pomocou orchestrácie **odovzdávania** v rámci Microsoft Agent Framework. Kľúčovou
myšlienkou pri hodnotení je, že **každý ťah agenta sa uchováva na strane servera** a identifikuje sa pomocou
`response_id`. Tieto ID odovzdávame hodnotiacej službe.

---

## Postup hodnotenia krok za krokom

[`agent-evals.py`](../../../lesson-3-agent-evals/agent-evals.py) implementuje šesťkrokový postup. Tu je vysvetlené, čo jednotlivé kroky robia
a prečo.

### Krok 1 — Spustite pracovný postup a sledujte ID odpovedí

Ukážka odovzdáva `store=True` v predvolených možnostiach každého agenta a spúšťa `workflow.run(query, stream=True)`. Pre každého agenta zaznamenáva každé jedinečné `AgentResponseUpdate.response_id`. ID odpovede identifikuje jednu uloženú odpoveď modelu, nie celú konverzáciu. Uložené odpovede sú surovým
materiálom na hodnotenie — hodnotíte *skutočné* odpovede, zodpovedajúce produkčným podmienkam, nie nanovo vygenerované
odpovede.

### Krok 2 — Zhrňte zachytené údaje

Stručný súhrn vypíše počet odpovedí vytvorených jednotlivými agentmi, aby ste mohli potvrdiť, že pracovný postup
skutočne využil agentov, ktorých chcete hodnotiť.

### Krok 3 — Načítajte konečné odpovede

Pre každého agenta sa načíta posledná `response_id` prostredníctvom klienta projektu kompatibilného s OpenAI
klienta (`project_client.get_openai_client().responses.retrieve(...)`) a môžete si prezrieť
text, ktorý sa bude hodnotiť.

### Krok 4 — Vytvorte hodnotenie

Hodnotenie sa vytvorí pomocou štyroch **vstavaných hodnotiacich nástrojov Foundry**:

| Hodnotiaci nástroj | `evaluator_name` | Čo meria |
|-----------|------------------|------------------|
| Relevantnosť | `builtin.relevance` | Odpovedá odpoveď na požiadavku používateľa? |
| Zakotvenosť | `builtin.groundedness` | Podporujú odpoveď získané/údaje nástrojov (alebo ide o halucináciu?)? |
| Presnosť volania nástrojov | `builtin.tool_call_accuracy` | Boli zavolané správne nástroje so správnymi argumentmi? |
| Využitie výstupov nástrojov | `builtin.tool_output_utilization` | Použil agent vo svojej odpovedi skutočne výsledky nástrojov? |

Každý hodnotiaci nástroj sa inicializuje nasadením určeným pomocou `AZURE_AI_MODEL_DEPLOYMENT_NAME`.

> **Prečo práve tieto štyri??** Relevantnosť a zakotvenosť merajú *kvalitu odpovede*; dva hodnotiace nástroje pre
> merajú *správanie agenta* — oblasť, ktorú tradičné metriky NLP vôbec nezachytia. V prípade systému, ktorý používa nástroje
> a viacerých agentov, sa skutočné regresie často skrývajú práve v metrikách nástrojov.

### Krok 5 — Spustite hodnotenie

Zachytené `response_id`sa odovzdajú službe `evals.runs.create(...)` ako zdroj údajov. Služba
spracuje každú uloženú odpoveď cez každý hodnotiaci nástroj.

### Krok 6 — Sledujte priebeh a čítajte výsledky

Po dokončení ukážka vypíše počty výsledkov a
**`report_url`** — priamy odkaz na portál Foundry, kde si môžete prezrieť skóre jednotlivých metrík,
úspešné/a neúspešné počty a jednotlivé posúdené odpovede. Neúspešné alebo zrušené spustenie vyvolá chybu. Ukážka prestane zisťovať stav po 15 minútach; tým sa **nezruší** cloudové spustenie. Na kontrolu v portáli použite vypísané ID.

---

## Spustite ho

```bash
python lesson-3-agent-evals/agent-evals.py
```

Predvolene sa vyhodnotí prvý vzorový dopyt
(`"I'm new here! Has anyone worked at Microsoft here?"`). Ďalšie dva vzorové dopyty na učenie a programovanie
sú zahrnuté v `run_evaluation_workflow()` — nahraďte premennú `query` a vyskúšajte scenáre smerovania
pri ktorých sa v jednom spustení zapojí viac agentov.

Očakávaný priebeh v konzole:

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

## Pozorovateľnosť a trasovanie

Hodnotenia vám povedia, *nakoľko dobré* boli odpovede; **pozorovateľnosť** vám povie, *čo sa stalo*
pri ich vytváraní. Skript hodnotenia používa uložené ID odpovedí a nezapína trasovanie ani nevyžaduje zdroj Application Insights. Ak ho chcete používať, pripojte k projektu Application Insights, nainštalujte voliteľný exportér vo virtuálnom prostredí a zapnite ho v `create_agents`, hneď po vytvorení `triage_client`:

```bash
python -m pip install "azure-monitor-opentelemetry>=1.8.10,<2"
```

```python
await triage_client.configure_azure_monitor(enable_sensitive_data=False)
```

Trasovanie použite na preskúmanie nízkeho skóre: napríklad či agent pre zamestnancov vôbec zavolal vyhľadávanie v súboroch. Pri skutočných údajoch o zamestnancoch nechajte zaznamenávanie citlivého obsahu vypnuté. Príjem telemetrie a jej uchovávanie môžu byť spoplatnené.

---

## Od „funguje“ k „je dobrý“: ako to využiť v praxi

- **Kontrola pred vydaním.** Pred
  nasadením nového promptu alebo modelu spustite hodnotenia na pevnej sade reprezentatívnych dopytov. Porovnajte skóre s predchádzajúcou verziou — pokles považujte za
  regresiu.
- **Nočný ukazovateľ kvality.** Naplánujte hodnotenie, aby zachytilo zmeny spôsobené posunom údajov alebo
  závislostí.
- **Kombinácia s dymovými testami.** Spustite [dymový test z lekcie 4](../lesson-4-agentdeployment/README.md#smoke-testing-the-hosted-agent-ci-gate)
  na nasadenom koncovom bode. Na dôkladnejšiu kontrolu kvality používajte hodnotenia podľa plánu alebo pred vydaním; v tomto kurze sa ani jedna z týchto živých kontrol nespúšťa automaticky pri každom zlúčení zmien.

---

## Poznámka o kompatibilite SDK

Ukážka používa klienta OpenAI pre konkrétny projekt a [zmluvu na hodnotenie uložených odpovedí](https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/cloud-evaluation-deployed-interactions). Pri práci podľa návodu zachovajte pripnuté závislosti kurzu. Ak metrika špecifická pre nástroj nemá skóre, skontrolujte, či daná odpoveď skutočne obsahovala volanie nástroja alebo jeho výstup; samotná odpoveď s odovzdaním úlohy nie je úplnou odpoveďou.

Knižnica klienta OpenAI môže zobraziť upozornenie na zastaranie rozhrania OpenAI Evals API. Táto ukážka volá **koncový bod vášho projektu Foundry,**, nie `api.openai.com`; zmluvu služby Azure nájdete v sprievodcovi Microsoft Foundry vyššie.

---

## Čo ďalej

Hodnotenie sa nekončí spustením do produkcie. [Lekcia 12](../lesson-12-production-monitoring/README.md) hodnotí živú prevádzku priebežným hodnotením, [lekcia 9](../lesson-9-agent-optimizer/README.md) využíva súbor údajov na hodnotenie na automatické zlepšovanie agenta (vo verzii Preview), a [lekcia 13](../lesson-13-agent-cicd/README.md) mení hodnotenia a dymové testy na kontrolné brány pri vytváraní žiadostí o stiahnutie zmien.

---

## Zdroje

- [Hodnotenie generatívnych modelov a aplikácií AI (Microsoft Learn)](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/evaluation-approach-gen-ai)
- [Vstavané hodnotiace nástroje pre generatívnu AI](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/evaluation-evaluators/agent-evaluators)
- [Pozorovateľnosť v Microsoft Foundry](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/observability)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [Orchestrácia odovzdávania úloh agentmi](https://learn.microsoft.com/en-us/agent-framework/workflows/orchestrations/handoff)
- [Prehľad Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Promptové agenty v Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Používanie nástroja Microsoft Copilot harness s promptovými agentmi (verzia Preview)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Oznámenie o Microsoft Copilot harness a odolnosť hostovaných agentov](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agenti využívajúci Microsoft Copilot harness v Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Porovnanie deklaratívnych agentov a agentov s vlastným modulom v Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integrácia Microsoft Agent Framework so službou Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Prehľad trasovania agentov a úvahy o nákladoch](https://learn.microsoft.com/en-us/azure/foundry/observability/concepts/trace-agent-concept)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Vyhlásenie o zodpovednosti**:
Tento dokument bol preložený pomocou AI prekladateľskej služby [Co-op Translator](https://github.com/Azure/co-op-translator). Hoci sa snažíme o presnosť, vezmite prosím na vedomie, že automatické preklady môžu obsahovať chyby alebo nepresnosti. Pôvodný dokument v jeho natívnom jazyku by mal byť považovaný za autoritatívny zdroj. Pre kritické informácie sa odporúča profesionálny ľudský preklad. Nie sme zodpovední za žiadne nedorozumenia alebo nesprávne interpretácie vyplývajúce z použitia tohto prekladu.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->