# Lekce 3: Evaluace agentů pomocí Microsoft Foundry

Vítejte ve třetí lekci kurzu **"Building AI Agents from Zero to Production"** kurzu!

V [Lekci 2](../lesson-2-agent-development/README.md) jste vytvořili agenty. V této lekci se
naučíte odpovídat na mnohem těžší otázku: **jsou vůbec dobří?** Nasadit agenta, který
běží, je snadné; vědět, zda správně směruje požadavky, opírá se o vaše data a správně používá své
nástroje – to odlišuje ukázku od produkčního systému.

V této lekci probereme:

- Proč je evaluace agentů důležitá a jak se liší od tradičního testování
- Rozdíl mezi **pozorovatelností**, **základními testy**, a **evaluacemi**
- Víceagentní pracovní postup, který budeme měřit
- Vestavěné evaluátory **Microsoft Foundry** (relevance, zakotvenosti, přesnosti volání nástrojů a využití výstupů nástrojů)
- Podrobný průvodce postupem evaluace v [`agent-evals.py`](../../../lesson-3-agent-evals/agent-evals.py)
- Jak jej spustit a číst výsledky

---

## Proč agenty evaluovat?

Tradiční jednotkový test ověřuje, že `add(2, 2) == 4`. Agenti takhle nefungují — stejný
prompt může při každém spuštění vytvořit jinak formulovanou odpověď, nástroje lze volat v různém pořadí a
„správnost“ je často otázkou míry, nikoli hodnotou ano/ne. Nemůžete ověřovat přesné řetězce.

Místo toho agenty evaluujete podle **dimenzí kvality** pomocí evaluátorů založených na modelech *modelovými evaluátory* (také
nazývanými „LLM-as-a-judge“) a deterministických kontrol používání nástrojů. Díky tomu zjistíte například:

- Odpověděla odpověď skutečně na otázku? (**relevance**)
- Je odpověď podložená načtenými daty, nebo si agent vymýšlel? (**zakotvenost**)
- Zavolal agent správný nástroj se správnými argumenty? (**přesnost volání nástrojů**)
- Využil agent skutečně to, co nástroj vrátil? (**využití výstupů nástrojů**)

### Tři vzájemně se doplňující vrstvy kvality

Nejde o konkurenční techniky — produkční agent využívá všechny tři:

| Vrstva | Otázka, na kterou odpovídá | Náklady | Kdy se spouští | Probráno v |
|-------|--------------------|------|--------------|------------|
| **Pozorovatelnost / a trasování** | *Co agent dělal, krok za krokem?* | Příjem a uchovávání telemetrie mohou být zpoplatněny | Průběžně v produkci, po konfiguraci | Tato lekce |
| **Základní testy** | *Je agent dostupný a dodržuje základní instrukce v promptu??* | Jedno nebo více volání aktivního modelu | V tomto kurzu ručně po nasazení | [Lekce 4](../lesson-4-agentdeployment/README.md#smoke-testing-the-hosted-agent-ci-gate) |
| **Evaluace** | *Jak **dobré** jsou odpovědi?* | Pomalejší, účtované podle využití modelu | Na vyžádání / každou noc / před vydáním | Tato lekce |

Základní testy odpovídají na otázku „rozbilo se to?“; evaluace na otázku „je to dobré?“. Potřebujete obojí.

---

## Předpoklady

1. Dokončená [Lekce 2](../lesson-2-agent-development/README.md) (agenti + vektorové úložiště).
2. Projekt **Microsoft Foundry** s rolí **Foundry User** a nasazením chatu pro hodnoticí model. Zkontrolujte [předpoklady pro cloudovou evaluaci](https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/cloud-evaluation#prerequisites).
3. **Azure CLI** s ověřeným přihlášením: `az login`.
4. **Python 3.12+** a aktivní virtuální prostředí z Lekce 2. V kořenovém adresáři úložiště spusťte:

   ```bash
   python -m pip install -r requirements.txt
   ```

5. Znovu použijte proměnné z kořenového adresáře úložiště `.env`:

   | Proměnná | Účel |
   |----------|---------|
   | `FOUNDRY_PROJECT_ENDPOINT` | Koncový bod projektu Foundry (`https://<account>.services.ai.azure.com/api/projects/<project>`). Čtou jej agenti `FoundryChatClient` **a** pomocník pro evaluaci. |
   | `FOUNDRY_MODEL` | Nasazení modelu, na kterém běží **agenti** běží (např. `gpt-5.1`). |
   | `FOUNDRY_CODING_MODEL` | Nasazení pro požadavky na programování (má výchozí hodnotu `gpt-5-codex`). |
   | `VECTOR_STORE_ID` | Vektorové úložiště zaměstnaneckého adresáře vytvořené v Lekci 2 |
   | `AZURE_AI_MODEL_DEPLOYMENT_NAME` | Nasazení modelu používané **evaluátory** (má výchozí hodnotu `FOUNDRY_MODEL`, poté `gpt-5.1`) |

> Samotné evaluátory využívají model, takže `AZURE_AI_MODEL_DEPLOYMENT_NAME`
> určuje nasazení, které provádí hodnocení — nemusí jít o stejný model, který používají vaši
> agenti.

---

## Pracovní postup, který evaluujeme

Než něco vyhodnotíte, musíte to nejdřív spustit. Tato lekce znovu využívá pracovní postup **Developer Onboarding**
s více agenty: koordinátor pro **třídění požadavků** předává úkol třem specialistům.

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

Pracovní postup je sestaven pomocí **předávání řízení** v orchestrace Microsoft Agent Framework. Klíčovou
myšlenkou evaluace je, že **každé kolo agenta se ukládá na straně serveru** a je identifikováno pomocí
`response_id`. Právě tato ID předáváme evaluační službě.

---

## Postup evaluace krok za krokem

[`agent-evals.py`](../../../lesson-3-agent-evals/agent-evals.py) implementuje šestikrokový postup. Tady je popis jednotlivých kroků
a jejich účelu.

### Krok 1 — Spusťte pracovní postup a sledujte ID odpovědí

Ukázka předává `store=True` do výchozích možností každého agenta a spouští `workflow.run(query, stream=True)`. U každého agenta zaznamenává každé jedinečné `AgentResponseUpdate.response_id`. ID odpovědi identifikuje jednu uloženou odpověď modelu, nikoli celou konverzaci. Uložené odpovědi jsou původním
materiálem pro evaluaci — hodnotíte *skutečné* odpovědi odpovídající produkčnímu prostředí, nikoli nově vygenerované
odpovědi.

### Krok 2 — Shrňte zachycená data

Rychlý souhrn vypíše počet odpovědí vytvořených jednotlivými agenty, takže můžete ověřit, že pracovní postup
skutečně zapojil agenty, které chcete hodnotit.

### Krok 3 — Načtěte finální odpovědi

U každého agenta se načte jeho poslední `response_id` prostřednictvím klienta projektu kompatibilního s OpenAI
klienta (`project_client.get_openai_client().responses.retrieve(...)`) a můžete si prohlédnout
text, který bude hodnocen.

### Krok 4 — Vytvořte evaluaci

Evaluace se vytvoří se čtyřmi **vestavěnými evaluátory Foundry**:

| Evaluátor | `evaluator_name` | Co měří |
|-----------|------------------|------------------|
| Relevance | `builtin.relevance` | Odpovídá odpověď na požadavek uživatele? |
| Zakotvenost | `builtin.groundedness` | Je odpověď podložená načtenými/daty nástrojů (a nejde o halucinaci?)? |
| Přesnost volání nástrojů | `builtin.tool_call_accuracy` | Byly zavolány správné nástroje se správnými argumenty? |
| Využití výstupů nástrojů | `builtin.tool_output_utilization` | Využil agent výsledky nástroje ve své odpovědi? |

Každý evaluátor se inicializuje nasazením určeným pomocí `AZURE_AI_MODEL_DEPLOYMENT_NAME`.

> **Proč právě tyto čtyři?** Relevance a zakotvenost měří *kvalitu odpovědi*; dva evaluátory nástrojů
> měří *agentní chování* — tedy aspekt, který tradiční metriky NLP zcela přehlížejí. U systému, který
> používá nástroje a více agentů, se skutečné regrese často skrývají právě v metrikách nástrojů.

### Krok 5 — Spusťte evaluaci

Zachycená `response_id`ID se předají do `evals.runs.create(...)` jako zdroj dat. Služba
znovu zpracuje každou uloženou odpověď pomocí všech evaluátorů.

### Krok 6 — Sledujte průběh a čtěte výsledky

Po dokončení ukázka vypíše počet výsledků a
**`report_url`** — přímý odkaz na portál Foundry, kde si můžete prohlédnout skóre jednotlivých metrik,
úspěšná/a neúspěšná spuštění i jednotlivé hodnocené odpovědi. Neúspěšné nebo zrušené spuštění vyvolá chybu. Ukázka přestane kontrolovat stav po 15 minutách; tím se cloudové spuštění **nezruší** . Pomocí vypsaného ID zkontrolujte portál.

---

## Spuštění

```bash
python lesson-3-agent-evals/agent-evals.py
```

Ve výchozím nastavení se vyhodnocuje první ukázkový dotaz
(`"I'm new here! Has anyone worked at Microsoft here?"`). Další dva ukázkové dotazy pro učení a programování
jsou zahrnuty v `run_evaluation_workflow()` — změňte proměnnou `query` a vyzkoušejte scénáře směrování
které v rámci jednoho spuštění zapojí více agentů.

Očekávaný průběh v konzoli:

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

## Pozorovatelnost a trasování

Evaluace vám řeknou, *jak dobré* byly odpovědi; **pozorovatelnost** vám řekne, *co se stalo*
při jejich vytváření. Evaluační skript používá uložená ID odpovědí, nezapíná trasování a nevyžaduje prostředek Application Insights. Chcete-li trasování povolit, připojte k projektu Application Insights, nainstalujte volitelný exportér do virtuálního prostředí a jednou jej zapněte v `create_agents`, hned po vytvoření `triage_client`:

```bash
python -m pip install "azure-monitor-opentelemetry>=1.8.10,<2"
```

```python
await triage_client.configure_azure_monitor(enable_sensitive_data=False)
```

Trasování použijte k prošetření nízkého skóre: například zda agent pro zaměstnance vůbec zavolal vyhledávání souborů. U skutečných údajů o zaměstnancích ponechte zaznamenávání citlivého obsahu vypnuté. Příjem a uchovávání telemetrie mohou být zpoplatněny.

---

## Od „běží“ k „je dobrý“: jak to využít v praxi

- **Kontrola před vydáním.** Před
  nasazením nového promptu nebo modelu spusťte evaluace nad pevnou sadou reprezentativních dotazů. Porovnejte skóre s předchozí verzí — pokles považujte za
  regresi.
- **Noční signál kvality.** Naplánujte evaluaci, která zachytí odchylky způsobené změnami dat nebo
  závislostí.
- **Kombinujte se základními testy.** Spusťte [základní test z Lekce 4](../lesson-4-agentdeployment/README.md#smoke-testing-the-hosted-agent-ci-gate)
  proti nasazenému koncovému bodu. Pro hlubší kontrolu kvality používejte evaluace podle plánu nebo před vydáním; v tomto kurzu se žádná z těchto kontrol nespouští automaticky při každém sloučení.

---

## Poznámka ke kompatibilitě SDK

Ukázka používá klienta OpenAI vymezeného pro projekt a [evaluační kontrakt uložených odpovědí](https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/cloud-evaluation-deployed-interactions). Při práci s průvodcem ponechte připnuté závislosti kurzu. Pokud metrika specifická pro nástroj nemá skóre, ověřte, zda daná odpověď skutečně obsahovala volání nástroje nebo jeho výstup; odpověď, která pouze předává řízení, není úplnou odpovědí.

Knihovna klienta OpenAI může zobrazit upozornění na zastaralé rozhraní Evals API od OpenAI. Tato ukázka volá **koncový bod vašeho projektu Foundry**, nikoli `api.openai.com`; informace o kontraktu služby Azure najdete ve výše uvedené příručce Microsoft Foundry.

---

## Kam dál

Evaluace nekončí spuštěním do produkce. [Lekce 12](../lesson-12-production-monitoring/README.md) průběžně vyhodnocuje skóre živého provozu, [Lekce 9](../lesson-9-agent-optimizer/README.md) využívá evaluační datovou sadu k automatickému zlepšování agenta (v předběžné verzi)a [Lekce 13](../lesson-13-agent-cicd/README.md) mění evaluace a základní testy na kontroly při vytváření žádostí o začlenění změn.

---

## Zdroje

- [Evaluace generativních modelů AI a aplikací (Microsoft Learn)](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/evaluation-approach-gen-ai)
- [Vestavěné evaluátory pro generativní AI](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/evaluation-evaluators/agent-evaluators)
- [Pozorovatelnost v Microsoft Foundry](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/observability)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [Orchestrace předávání řízení mezi agenty](https://learn.microsoft.com/en-us/agent-framework/workflows/orchestrations/handoff)
- [Přehled Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Agenti promptů ve Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Použití Microsoft Copilot harness s agenty promptů (předběžná verze)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Oznámení Microsoft Copilot harness a odolnost hostovaných agentů](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agenti využívající Microsoft Copilot harness v Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Porovnání deklarativních agentů a agentů s vlastním modulem pro Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integrace Microsoft Agent Framework s Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Přehled trasování agentů a související náklady](https://learn.microsoft.com/en-us/azure/foundry/observability/concepts/trace-agent-concept)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Prohlášení o omezení odpovědnosti**:
Tento dokument byl přeložen pomocí AI překladatelské služby [Co-op Translator](https://github.com/Azure/co-op-translator). Přestože usilujeme o co největší přesnost, mějte prosím na paměti, že automatizované překlady mohou obsahovat chyby nebo nepřesnosti. Originální dokument v jeho mateřském jazyce by měl být považován za autoritativní zdroj. Pro kritické informace se doporučuje profesionální lidský překlad. Nejsme odpovědní za jakékoli nedorozumění nebo nesprávné interpretace vzniklé použitím tohoto překladu.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->