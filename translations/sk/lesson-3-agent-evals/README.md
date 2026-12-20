# Lekcia 3: Hodnotenie agentov pomocou Microsoft Foundry

Vitajte na tretej lekcii kurzu **"Building AI Agents from Zero to Production"** kurzu!

V [Lekcii 2](../lesson-2-agent-development/README.md) ste vytvorili agentov. V tejto lekcii sa
naučíte odpovedať na oveľa náročnejšiu otázku: **sú vôbec dobrí?** Nasadiť agenta, ktorý
funguje, je jednoduché; zistiť, či správne smeruje požiadavky, čerpá z vašich údajov a správne používa svoje
nástroje, odlišuje ukážku od produkčného systému.

V tejto lekcii sa budeme venovať:

- Prečo je hodnotenie agentov dôležité a čím sa líši od tradičného testovania
- Rozdielu medzi **pozorovateľnosťou**, **testami základnej funkčnosti**, a **hodnoteniami**
- Viacagentovému pracovnému postupu, ktorý budeme merať
- Zabudovaným **hodnotiteľom Microsoft Foundry** (relevantnosti, zakotvenosti, presnosti volaní nástrojov a využitia výstupov nástrojov)
- Podrobnému návodu na postup hodnotenia v [`agent-evals.py`](../../../lesson-3-agent-evals/agent-evals.py)
- Ako ho spustiť a čítať výsledky

---

## Prečo hodnotiť agentov?

Tradičný jednotkový test overuje, že `add(2, 2) == 4`. Agenti takto nefungujú — ten istý
pokyn môže pri každom spustení vytvoriť inak formulovanú odpoveď, nástroje možno volať v rôznom poradí a
„správnosť“ je často otázkou miery, nie binárnej hodnoty. Nemôžete overovať presné reťazce.

Namiesto toho hodnotíte agentov podľa **rozmerov kvality** pomocou hodnotiteľov *založených na modeloch* (nazývaných aj
„LLM ako rozhodca“) a deterministických kontrol používania nástrojov. Takto zistíte napríklad:

- Odpovedala odpoveď naozaj na otázku? (**relevantnosť**)
- Podporujú odpoveď získané údaje alebo si agent vymýšľal? (**zakotvenosť**)
- Zavolal agent správny nástroj so správnymi argumentmi? (**presnosť volania nástrojov**)
- Využil agent skutočne to, čo nástroj vrátil? (**využitie výstupu nástroja**)

### Tri navzájom sa dopĺňajúce vrstvy kvality

Nejde o konkurenčné techniky — produkčný agent využíva všetky tri:

| Vrstva | Otázka, na ktorú odpovedá | Náklady | Kedy sa spúšťa | Preberá sa v |
|-------|--------------------|------|--------------|------------|
| **Pozorovateľnosť / trasovanie** | *Čo agent urobil, krok za krokom?* | Príjem a uchovávanie telemetrie môžu byť spoplatnené | Priebežne v produkcii po konfigurácii | Táto lekcia |
| **Testy základnej funkčnosti** | *Je agent dostupný a dodržiava základné pokyny?* | Jedno alebo viac živých volaní modelu | V tomto kurze manuálne po nasadení | [Lekcia 4](../lesson-4-agentdeployment/README.md#smoke-testing-the-hosted-agent-ci-gate) |
| **Hodnotenia** | *Nakoľko **dobré** sú odpovede?* | Pomalšie, účtované podľa využitia modelu | Na požiadanie / každú noc / pred vydaním | Táto lekcia |

Testy základnej funkčnosti odpovedajú na otázku „pokazilo sa to?“; hodnotenia odpovedajú na otázku „je to dobré?“. Potrebujete oboje.

---

## Predpoklady

1. Dokončená [Lekcia 2](../lesson-2-agent-development/README.md) (agenti + vektorové úložisko).
2. Projekt **Microsoft Foundry** s rolou **Foundry User** a nasadeným chatovacím modelom pre hodnotiteľa. Pozrite si [predpoklady cloudového hodnotenia](https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/cloud-evaluation#prerequisites).
3. **Azure CLI** s overeným prístupom: `az login`.
4. **Python 3.12+** a aktivovaným virtuálnym prostredím z lekcie 2. V koreňovom adresári repozitára:

   ```bash
   python -m pip install -r requirements.txt
   ```

5. Znovu použite nastavenie v koreňovom adresári repozitára `.env`:

   | Premenná | Účel |
   |----------|---------|
   | `FOUNDRY_PROJECT_ENDPOINT` | Koncový bod projektu Foundry (`https://<account>.services.ai.azure.com/api/projects/<project>`). Čítajú ho agenti `FoundryChatClient` **a** pomocná funkcia hodnotenia. |
   | `FOUNDRY_MODEL` | Nasadenie modelu, na ktorom bežia **agenti** bežia (napr. `gpt-5.1`). |
   | `FOUNDRY_CODING_MODEL` | Nasadenie modelu pre požiadavky na programovanie (má predvolenú hodnotu `gpt-5-codex`). |
   | `VECTOR_STORE_ID` | Vektorové úložisko zamestnancov vytvorené v lekcii 2 |
   | `AZURE_AI_MODEL_DEPLOYMENT_NAME` | Nasadenie modelu, ktoré používajú **hodnotitelia** (má predvolenú hodnotu `FOUNDRY_MODEL`, potom `gpt-5.1`) |

> Samotní hodnotitelia sú poháňaní modelom, takže `AZURE_AI_MODEL_DEPLOYMENT_NAME`
> určuje nasadenie, ktoré vykonáva hodnotenie — nemusí ísť o ten istý model, aký používajú vaši
> agenti.

---

## Pracovný postup, ktorý hodnotíme

Ak chcete niečo hodnotiť, najprv to musíte spustiť. V tejto lekcii sa znova používa **pracovný postup Developer Onboarding**
: viacagentový pracovný postup, v ktorom **koordinátor triedenia** odovzdáva úlohy trom špecialistom.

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

Pracovný postup je zostavený pomocou **odovzdávania riadenia** v rámci orchestrácie Microsoft Agent Framework. Pri hodnotení je dôležité
to, že **každý ťah agenta sa ukladá na strane servera** a identifikuje sa pomocou
`response_id`. Tieto ID odovzdávame hodnotiacej službe.

---

## Postup hodnotenia krok za krokom

[`agent-evals.py`](../../../lesson-3-agent-evals/agent-evals.py) implementuje šesťkrokový postup. Tu je vysvetlenie jednotlivých krokov
a ich účelu.

### Krok 1 — Spustenie pracovného postupu a sledovanie ID odpovedí

Ukážka odovzdáva `store=True` v predvolených možnostiach každého agenta a spúšťa `workflow.run(query, stream=True)`. Pre každého agenta zaznamenáva každé jedinečné `AgentResponseUpdate.response_id`. ID odpovede identifikuje jednu uloženú odpoveď modelu, nie celú konverzáciu. Uložené odpovede sú nespracovaným
materiálom na hodnotenie — hodnotíte *skutočné* odpovede v podobe zodpovedajúcej produkcii, nie opätovne vygenerované
odpovede.

### Krok 2 — Zhrnutie zachytených údajov

Krátke zhrnutie vypíše počet odpovedí vytvorených jednotlivými agentmi, aby ste si mohli overiť, že pracovný postup
skutočne využil agentov, ktorých chcete hodnotiť.

### Krok 3 — Načítanie konečných odpovedí

Pre každého agenta sa načíta posledná `response_id` prostredníctvom klienta projektu kompatibilného s OpenAI
klientom (`project_client.get_openai_client().responses.retrieve(...)`) a môžete si prezrieť
text, ktorý sa bude hodnotiť.

### Krok 4 — Vytvorenie hodnotenia

Hodnotenie sa vytvorí pomocou štyroch **zabudovaných hodnotiteľov Foundry**:

| Hodnotiteľ | `evaluator_name` | Čo meria |
|-----------|------------------|------------------|
| Relevantnosť | `builtin.relevance` | Odpovedá reakcia na požiadavku používateľa? |
| Zakotvenosť | `builtin.groundedness` | Podporujú reakciu získané údaje z/nástrojov (alebo ide o halucináciu?)? |
| Presnosť volania nástrojov | `builtin.tool_call_accuracy` | Boli zavolané správne nástroje so správnymi argumentmi? |
| Využitie výstupu nástroja | `builtin.tool_output_utilization` | Použil agent vo svojej odpovedi skutočne výsledky nástroja? |

Každý hodnotiteľ sa inicializuje pomocou nasadenia určeného v `AZURE_AI_MODEL_DEPLOYMENT_NAME`.

> **Prečo práve tieto štyri?** Relevantnosť a zakotvenosť merajú *kvalitu odpovede*; dvaja hodnotitelia nástrojov merajú
> správanie agenta *pri používaní nástrojov* — oblasť, ktorú tradičné metriky NLP úplne prehliadajú. V systéme, ktorý
> používa nástroje a viacerých agentov, sa skutočné regresie často skrývajú práve v metrikách nástrojov.

### Krok 5 — Spustenie hodnotenia

Zachytené `response_id`ID sa odovzdajú do `evals.runs.create(...)` ako zdroj údajov. Služba
opätovne prehráva každú uloženú odpoveď cez všetkých hodnotiteľov.

### Krok 6 — Monitorovanie a čítanie výsledkov

Po dokončení ukážka vypíše počty výsledkov a
**`report_url`** — priamy odkaz na portál Foundry, kde si môžete prezrieť skóre jednotlivých metrík,
úspešné/a neúspešné počty aj jednotlivé vyhodnotené odpovede. Neúspešné alebo zrušené spustenie vyvolá chybu. Ukážka prestane čakať po 15 minútach; tým sa **nezruší** cloudové spustenie. Na kontrolu v portáli použite vypísané ID.

---

## Spustenie

```bash
python lesson-3-agent-evals/agent-evals.py
```

Predvolene sa hodnotí prvý ukážkový dotaz
(`"I'm new here! Has anyone worked at Microsoft here?"`). Ďalšie dva ukážkové dotazy na učenie a programovanie
sú zahrnuté v `run_evaluation_workflow()` — zmeňte `query` premennú a vyskúšajte smerovacie scenáre
ktoré v rámci jedného spustenia využijú viac agentov.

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
pri ich vytváraní. Skript hodnotenia používa uložené ID odpovedí a nezapína trasovanie ani nevyžaduje prostriedok Application Insights. Ak ho chcete použiť, pripojte k projektu Application Insights, nainštalujte voliteľný exportér do virtuálneho prostredia a raz ho zapnite v `create_agents`, hneď po vytvorení `triage_client`:

```bash
python -m pip install "azure-monitor-opentelemetry>=1.8.10,<2"
```

```python
await triage_client.configure_azure_monitor(enable_sensitive_data=False)
```

Trasovanie použite na preskúmanie nízkeho skóre: napríklad či agent pre zamestnancov vôbec zavolal vyhľadávanie súborov. Pri skutočných údajoch o zamestnancoch nechajte zaznamenávanie citlivého obsahu vypnuté. Príjem a uchovávanie telemetrie môžu byť spoplatnené.

---

## Od „funguje“ k „je dobrý“: ako to využiť v praxi

- **Kontrola pred vydaním.** Spúšťajte hodnotenia na pevnej množine reprezentatívnych dotazov pred
  nasadením nového pokynu alebo modelu. Porovnajte skóre s predchádzajúcou verziou — pokles považujte za
  regresiu.
- **Signál kvality každú noc.** Naplánujte hodnotenie, aby zachytilo odchýlky spôsobené zmenami údajov alebo
  závislostí.
- **Kombinujte s testami základnej funkčnosti.** Spúšťajte [test základnej funkčnosti z lekcie 4](../lesson-4-agentdeployment/README.md#smoke-testing-the-hosted-agent-ci-gate)
  voči nasadenému koncovému bodu. Na dôkladnejšiu kontrolu kvality používajte hodnotenia podľa plánu alebo pred vydaním; v tomto kurze sa ani jedna živá kontrola nespúšťa automaticky pri každom zlúčení.

---

## Poznámka ku kompatibilite SDK

Ukážka používa klienta OpenAI viazaného na projekt a [zmluvu hodnotenia uložených odpovedí](https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/cloud-evaluation-deployed-interactions). Pri prechádzaní návodu ponechajte pripnuté závislosti kurzu. Ak metrika špecifická pre nástroj nemá skóre, overte, či daná odpoveď skutočne obsahovala volanie nástroja alebo jeho výstup; odpoveď obsahujúca iba odovzdanie riadenia nie je úplnou odpoveďou.

Knižnica klienta OpenAI môže zobraziť upozornenie na ukončenie podpory rozhrania Evals API od OpenAI. Táto ukážka volá **koncový bod vášho projektu Foundry**, a nie `api.openai.com`; informácie o zmluve služby Azure nájdete vo vyššie uvedenej príručke Microsoft Foundry.

---

## Čo ďalej

Hodnotenie sa nasadením nekončí. [Lekcia 12](../lesson-12-production-monitoring/README.md) priebežne hodnotí živú prevádzku, [Lekcia 9](../lesson-9-agent-optimizer/README.md) používa hodnotiaci súbor údajov na automatické zlepšovanie agenta vo verzii (Preview)a [Lekcia 13](../lesson-13-agent-cicd/README.md) mení hodnotenia a testy základnej funkčnosti na kontrolné brány pri žiadostiach o zlúčenie.

---

## Zdroje

- [Hodnotenie generatívnych modelov a aplikácií umelej inteligencie (Microsoft Learn)](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/evaluation-approach-gen-ai)
- [Zabudovaní hodnotitelia pre generatívnu umelú inteligenciu](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/evaluation-evaluators/agent-evaluators)
- [Pozorovateľnosť v Microsoft Foundry](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/observability)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [Orchestrácia odovzdávania riadenia medzi agentmi](https://learn.microsoft.com/en-us/agent-framework/workflows/orchestrations/handoff)
- [Prehľad služby Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Agenti s pokynmi v Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Použitie nástroja Microsoft Copilot harness s agentmi s pokynmi (Preview)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Oznámenie o nástroji Microsoft Copilot harness a odolnosti hostovaných agentov](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agenti využívajúci Microsoft Copilot harness v Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Porovnanie deklaratívnych agentov a agentov s vlastným nástrojom v Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integrácia Microsoft Agent Framework so službou Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Prehľad trasovania agentov a úvahy o nákladoch](https://learn.microsoft.com/en-us/azure/foundry/observability/concepts/trace-agent-concept)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Vyhlásenie o zodpovednosti**:
Tento dokument bol preložený pomocou AI prekladateľskej služby [Co-op Translator](https://github.com/Azure/co-op-translator). Hoci sa snažíme o presnosť, vezmite prosím na vedomie, že automatické preklady môžu obsahovať chyby alebo nepresnosti. Pôvodný dokument v jeho natívnom jazyku by mal byť považovaný za autoritatívny zdroj. Pre kritické informácie sa odporúča profesionálny ľudský preklad. Nie sme zodpovední za žiadne nedorozumenia alebo nesprávne interpretácie vyplývajúce z použitia tohto prekladu.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->