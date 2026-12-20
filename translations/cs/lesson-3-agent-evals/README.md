# Lekce 3: Hodnocení agentů pomocí Microsoft Foundry

Vítejte u třetí lekce kurzu **"Stavba AI agentů od nuly do produkce"** kurzu!

V [Lekci 2](../lesson-2-agent-development/README.md) jste vytvořili agenty. V této lekci se
naučíte odpovědět na mnohem obtížnější otázku: **jsou vůbec dobří?** Nasadit agenta, který
funguje, je snadné; vědět, zda správně směruje požadavky, opírá se o vaše data a správně používá své
nástroje, je to, co odlišuje ukázku od produkčního systému.

V této lekci se budeme věnovat těmto tématům:

- Proč je hodnocení agentů důležité a v čem se liší od tradičního testování
- Rozdílu mezi **pozorovatelností**, **základními testy**, a **hodnocením**
- Víceagentnímu pracovnímu postupu, který budeme měřit
- Vestavěným hodnotitelům v **Microsoft Foundry** (relevance, ukotvenost, přesnosti volání nástrojů a využití výstupů nástrojů)
- Podrobnému průchodu procesem hodnocení v [`agent-evals.py`](../../../lesson-3-agent-evals/agent-evals.py)
- Jak jej spustit a číst výsledky

---

## Proč agenty hodnotit?

Tradiční jednotkový test ověřuje, že `add(2, 2) == 4`. Agenti takto nefungují — tentýž
prompt může při každém spuštění vytvořit jinou formulaci, nástroje lze volat v různém pořadí a
„správnost“ se často posuzuje spíše jako míra než jako ano či ne. Přesné řetězce ověřovat nelze.

Místo toho hodnotíte agenty podle **dimenzí kvality** pomocí hodnotitelů založených na modelech *hodnotitelů* (také
označovaných jako „LLM jako rozhodčí“) a deterministických kontrol využití nástrojů. Zjistíte tak například:

- Odpověděla odpověď skutečně na otázku? (**relevance**)
- Opírá se odpověď o načtená data, nebo si agent vymýšlel? (**ukotvenost**)
- Zavolal agent správný nástroj se správnými argumenty? (**přesnost volání nástrojů**)
- Využil agent skutečně to, co nástroj vrátil? (**využití výstupů nástrojů**)

### Tři vzájemně se doplňující vrstvy kvality

Nejde o vzájemně konkurenční techniky — produkční agent využívá všechny tři:

| Vrstva | Na jakou otázku odpovídá | Náklady | Kdy se spouští | V této lekci |
|-------|--------------------|------|--------------|------------|
| **Pozorovatelnost / trasování** | *Co agent udělal, krok za krokem?* | Zpracování a uchovávání telemetrie může být zpoplatněno | Průběžně v produkčním prostředí po konfiguraci | Tato lekce |
| **Základní testy** | *Je agent dostupný a dodržuje základní pokyny v promptu??* | Jedno nebo více volání živého modelu | V tomto kurzu ručně po nasazení | [Lekce 4](../lesson-4-agentdeployment/README.md#smoke-testing-the-hosted-agent-ci-gate) |
| **Hodnocení** | *Jak **dobré** jsou odpovědi?* | Pomalejší, náklady se počítají podle využití modelu | Na vyžádání / Každou noc / Před vydáním | Tato lekce |

Základní testy odpovídají na otázku „rozbilo se to?“, hodnocení na otázku „je to dobré?“. Potřebujete obojí.

---

## Předpoklady

1. Dokončili jste [Lekci 2](../lesson-2-agent-development/README.md) (agenti + vektorové úložiště).
2. Projekt **Microsoft Foundry** s rolí **Foundry User** a nasazeným chatovacím modelem pro rozhodčího. Ověřte si [předpoklady cloudového hodnocení](https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/cloud-evaluation#prerequisites).
3. **Azure CLI** s ověřeným přihlášením: `az login`.
4. **Python 3.12+** a aktivním virtuálním prostředím z Lekce 2. V kořenovém adresáři úložiště spusťte:

   ```bash
   python -m pip install -r requirements.txt
   ```

5. Znovu použijte nastavení v kořenovém adresáři úložiště `.env`:

   | Proměnná | Účel |
   |----------|---------|
   | `FOUNDRY_PROJECT_ENDPOINT` | Koncový bod projektu Foundry (`https://<account>.services.ai.azure.com/api/projects/<project>`). Čtou ho agenti z `FoundryChatClient` **a** pomocná funkce pro hodnocení. |
   | `FOUNDRY_MODEL` | Nasazení modelu, na kterém **agenti** běží (např. `gpt-5.1`). |
   | `FOUNDRY_CODING_MODEL` | Nasazení pro požadavky na programování (je výchozí hodnotou `gpt-5-codex`). |
   | `VECTOR_STORE_ID` | Vektorové úložiště zaměstnanců vytvořené v Lekci 2 |
   | `AZURE_AI_MODEL_DEPLOYMENT_NAME` | Nasazení modelu používané **hodnotiteli** (má výchozí hodnotu `FOUNDRY_MODEL`, poté `gpt-5.1`) |

> Samotní hodnotitelé jsou poháněni modelem, takže `AZURE_AI_MODEL_DEPLOYMENT_NAME`
> určuje, které nasazení provádí hodnocení — nemusí jít o stejný model, který používají vaši
> agenti.

---

## Pracovní postup, který hodnotíme

Než můžete něco hodnotit, musíte to nejprve spustit. Tato lekce znovu používá **pracovní postup pro zaškolení vývojářů**
s více agenty: koordinátor **třídění požadavků** předává úkol třem specialistům.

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

Pracovní postup je vytvořen pomocí **předávání řízení** v rámci orchestrace. Klíčovou
myšlenkou hodnocení je, že **každé kolo agenta se ukládá na straně serveru** a identifikuje se pomocí
`response_id`. Tato ID předáváme službě pro hodnocení.

---

## Proces hodnocení krok za krokem

[`agent-evals.py`](../../../lesson-3-agent-evals/agent-evals.py) implementuje šestikrokový proces. Zde je popsáno, co jednotlivé kroky dělají
a proč.

### Krok 1 — Spusťte pracovní postup a sledujte ID odpovědí

Ukázka předává `store=True` do výchozích možností každého agenta a spouští `workflow.run(query, stream=True)`. U každého agenta zaznamenává každé jedinečné `AgentResponseUpdate.response_id`. ID odpovědi označuje jednu uloženou odpověď modelu, nikoli celou konverzaci. Uložené odpovědi jsou původním
materiálem pro hodnocení — hodnotíte *skutečné* odpovědi podobné těm z produkčního prostředí, nikoli znovu vygenerované
odpovědi.

### Krok 2 — Shrňte zachycená data

Rychlý souhrn vypíše počet odpovědí vytvořených jednotlivými agenty, abyste mohli ověřit, že pracovní postup
skutečně využil agenty, které chcete hodnotit.

### Krok 3 — Načtěte závěrečné odpovědi

U každého agenta se načte poslední `response_id` prostřednictvím klienta projektu kompatibilního s OpenAI
klienta (`project_client.get_openai_client().responses.retrieve(...)`) a vy si tak můžete prohlédnout
text, který bude hodnocen.

### Krok 4 — Vytvořte hodnocení

Hodnocení se vytvoří se čtyřmi **vestavěnými hodnotiteli Foundry**:

| Hodnotitel | `evaluator_name` | Co měří |
|-----------|------------------|------------------|
| Relevance | `builtin.relevance` | Odpovídá odpověď požadavku uživatele? |
| Ukotvenost | `builtin.groundedness` | Opírá se odpověď o načtená/data nástrojů (a nejde o výmysl?)? |
| Přesnost volání nástrojů | `builtin.tool_call_accuracy` | Byly zavolány správné nástroje se správnými argumenty? |
| Využití výstupů nástrojů | `builtin.tool_output_utilization` | Využil agent skutečně výsledky nástroje ve své odpovědi? |

Každý hodnotitel se inicializuje pomocí nasazení určeného v `AZURE_AI_MODEL_DEPLOYMENT_NAME`.

> **Proč právě tyto čtyři??** Relevance a ukotvenost měří *kvalitu odpovědi*; dva hodnotitelé nástrojů měří
> chování agenta *založené na autonomním jednání* — oblast, kterou tradiční metriky NLP zcela opomíjejí. U systému, který používá
> nástroje a více agentů, se skutečné regrese často skrývají právě v metrikách nástrojů.

### Krok 5 — Spusťte hodnocení

Zachycená `response_id`ID se předají jako zdroj dat do `evals.runs.create(...)` . Služba
znovu přehraje každou uloženou odpověď prostřednictvím všech hodnotitelů.

### Krok 6 — Sledujte průběh a čtěte výsledky

Po dokončení ukázka vypíše počty výsledků a
**`report_url`** — přímý odkaz na portál Foundry, kde můžete prohlédnout skóre jednotlivých metrik,
počty úspěšných/a neúspěšných případů i jednotlivé vyhodnocené odpovědi. Neúspěšné nebo zrušené spuštění vyvolá chybu. Ukázka přestane čekat po 15 minutách; tím se **nezruší** cloudové spuštění. Pomocí vypsaného ID ho zkontrolujte na portálu.

---

## Spusťte to

```bash
python lesson-3-agent-evals/agent-evals.py
```

Ve výchozím nastavení se hodnotí první ukázkový dotaz
(`"I'm new here! Has anyone worked at Microsoft here?"`). Další dva ukázkové dotazy pro učení a programování
jsou zahrnuté v `run_evaluation_workflow()` — změňte proměnnou `query` a vyzkoušejte scénáře směrování
které v rámci jednoho spuštění využijí více agentů.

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

Hodnocení vám řekne, *jak dobré* byly odpovědi; **pozorovatelnost** vám řekne, *co se stalo*
při jejich tvorbě. Skript pro hodnocení používá uložená ID odpovědí a nezapíná trasování ani nevyžaduje prostředek Application Insights. Pokud ho chcete použít, připojte k projektu Application Insights, nainstalujte do virtuálního prostředí volitelný exportér a jednou ho zapněte v `create_agents`, hned po vytvoření `triage_client`:

```bash
python -m pip install "azure-monitor-opentelemetry>=1.8.10,<2"
```

```python
await triage_client.configure_azure_monitor(enable_sensitive_data=False)
```

Trasování použijte k prošetření nízkého skóre: například zda agent pro zaměstnance vůbec zavolal vyhledávání souborů. Při práci se skutečnými údaji zaměstnanců ponechte zaznamenávání citlivého obsahu vypnuté. Zpracování a uchovávání telemetrie může být zpoplatněno.

---

## Od „funguje“ k „je dobrý“: jak to využít v praxi

- **Kontrola před vydáním.** Před
  nasazením nového promptu nebo modelu spusťte hodnocení nad pevnou sadou reprezentativních dotazů. Porovnejte skóre s předchozí verzí — pokles považujte za
  regresi.
- **Signál kvality každou noc.** Naplánujte hodnocení, které zachytí odchylky způsobené změnami dat nebo
  závislostí.
- **Kombinujte se základními testy.** Spusťte [základní test z Lekce 4](../lesson-4-agentdeployment/README.md#smoke-testing-the-hosted-agent-ci-gate)
  proti nasazenému koncovému bodu. Pro hlubší kontrolu kvality používejte hodnocení podle plánu nebo před vydáním; v tomto kurzu se žádná z těchto kontrol nespouští automaticky při každém sloučení změn.

---

## Poznámka ke kompatibilitě SDK

Ukázka používá klienta OpenAI vázaného na projekt a [kontrakt pro hodnocení uložených odpovědí](https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/cloud-evaluation-deployed-interactions). Při práci podle tohoto návodu ponechte připnuté závislosti kurzu. Pokud metrika specifická pro nástroj nemá skóre, ověřte, zda daná odpověď skutečně obsahovala volání nástroje nebo jeho výstup; odpověď tvořená pouze předáním řízení není úplnou odpovědí.

Knihovna klienta OpenAI může zobrazit upozornění na zastaralost rozhraní Evals API od OpenAI. Tato ukázka volá **koncový bod vašeho projektu Foundry**, nikoli `api.openai.com`; pro kontrakt služby Azure použijte výše uvedenou příručku Microsoft Foundry.

---

## Kam dál

Hodnocení nekončí spuštěním do produkce. [Lekce 12](../lesson-12-production-monitoring/README.md) hodnotí živý provoz průběžným hodnocením, [Lekce 9](../lesson-9-agent-optimizer/README.md) využívá datovou sadu hodnocení k automatickému vylepšení agenta (ve verzi Preview)a [Lekce 13](../lesson-13-agent-cicd/README.md) mění hodnocení a základní testy na kontroly žádostí o začlenění změn.

---

## Zdroje

- [Hodnocení generativních modelů AI a aplikací (Microsoft Learn)](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/evaluation-approach-gen-ai)
- [Vestavění hodnotitelé pro generativní AI](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/evaluation-evaluators/agent-evaluators)
- [Pozorovatelnost v Microsoft Foundry](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/observability)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [Orchestrace předávání řízení mezi agenty](https://learn.microsoft.com/en-us/agent-framework/workflows/orchestrations/handoff)
- [Přehled služby Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Promptové agenty ve Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Použití Microsoft Copilot harness s promptovými agenty (verze Preview)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Oznámení Microsoft Copilot harness a odolnost hostovaných agentů](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agenti využívající Microsoft Copilot harness v Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Porovnání deklarativních agentů a agentů s vlastním modulem pro Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integrace Microsoft Agent Framework se službou Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Přehled trasování agentů a úvahy o nákladech](https://learn.microsoft.com/en-us/azure/foundry/observability/concepts/trace-agent-concept)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Prohlášení o omezení odpovědnosti**:
Tento dokument byl přeložen pomocí AI překladatelské služby [Co-op Translator](https://github.com/Azure/co-op-translator). Přestože usilujeme o co největší přesnost, mějte prosím na paměti, že automatizované překlady mohou obsahovat chyby nebo nepřesnosti. Originální dokument v jeho mateřském jazyce by měl být považován za autoritativní zdroj. Pro kritické informace se doporučuje profesionální lidský překlad. Nejsme odpovědní za jakékoli nedorozumění nebo nesprávné interpretace vzniklé použitím tohoto překladu.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->