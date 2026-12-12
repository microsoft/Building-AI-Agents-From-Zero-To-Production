# Lekce 12: Monitorování agentů v produkčním prostředí (trasování, KQL, průběžné vyhodnocování)

> **Stav:** ověřeno 10. prosince 2026. Trasování na straně serveru je obecně dostupné; trasování na straně klienta
> trasování, průběžné vyhodnocování a upozornění na vyhodnocení jsou ve **(verzi Preview)**. Kroky, které byly provedeny
> v živém projektu Microsoft Foundry, jsou uvedeny v části **Co je ověřeno**.

[Lekce 3](../lesson-3-agent-evals/README.md) vás naučila vyhodnocovat agenta před spuštěním a
představila pozorovatelnost. Tato lekce se zaměřuje na dobu **po spuštění**: zjistíte, co skuteční uživatelé
zažívají, jaká je rychlost a cena a zda se kvalita postupně nezhoršuje, aniž byste museli ručně číst protokoly.

## Co se naučíte

- Připojit prostředek **Application Insights** založený na pracovním prostoru k projektu Foundry, aby každé spuštění agenta vytvářelo trasování.
- Přidat **trasování na straně klienta** (ve verzi Preview) aby váš vlastní kód a spuštění agenta sdílely stejné ID trasování.
- Dotazovat se na telemetrii pomocí **KQL**: nedávná spuštění, percentily latence, míru chyb, využití tokenů a náklady.
- Připojit pravidlo **průběžného vyhodnocování** (ve verzi Preview) aby se automaticky vyhodnocoval vzorek živých odpovědí, a poté zobrazit skóre.
- Zjistit, co `azd ai agent monitor` dělá (pouze hostovaní agenti) a kam patří upozornění.

## Požadavky

- Dokončené lekce 1–3; projekt Microsoft Foundry s nasazením `gpt-5.1` ; `az login` dokončeno.
- Python 3.12+ a `pip install -r requirements.txt` v kořenovém adresáři úložiště a také
  `pip install -r lesson-12-production-monitoring/requirements.txt`.
- Oprávnění k vytvoření prostředku Application Insights a pracovního prostoru Log Analytics, **Čtenář Log Analytics**
  pro spouštění dotazů a **Uživatel Foundry** pro spravovanou identitu projektu (potřebnou pro pravidla vyhodnocování).
- `cp lesson-12-production-monitoring/.env.example lesson-12-production-monitoring/.env` a vyplnění zástupných symbolů.

## 1. Připojení Application Insights k projektu

Vytvořte pracovní prostor Log Analytics a prostředek Application Insights založený na pracovním prostoru a pak je připojte:
na portálu Foundry zvolte **Provoz > Správa** (nebo **Vytváření > Agenti > Trasování**) a **Připojit** prostředek
Application Insights. Trasování výzev a hostovaných agentů na straně serveru pak začne proudit automaticky;
nemusíte přidávat žádný kód.

Portál to provede jediným kliknutím. Pokud chcete proces skriptovat, vytvořte prostředky pomocí `az`, potom přidejte k projektu
připojení kategorie `AppInsights` (připojení je v ARM podřízené projektu):

```powershell
az monitor log-analytics workspace create -g <rg> -n <workspace>
az monitor app-insights component create -g <rg> -a <app-insights> -l <region> --workspace <workspace-id> --kind web
az monitor app-insights component show -g <rg> -a <app-insights> --query connectionString -o tsv
```

```bash
az monitor log-analytics workspace create -g <rg> -n <workspace>
az monitor app-insights component create -g <rg> -a <app-insights> -l <region> --workspace <workspace-id> --kind web
az monitor app-insights component show -g <rg> -a <app-insights> --query connectionString -o tsv
```

Řetězec připojení vložte do `.env` jako `APPLICATIONINSIGHTS_CONNECTION_STRING` a ID ARM komponenty jako
`APPINSIGHTS_RESOURCE_ID`. Při vytvoření prostředku App Insights se také vytvoří pravidlo *Detekce anomálií selhání* inteligentního detektoru
upozornění ve skupině prostředků; nezapomeňte na něj při [úklidu](#clean-up).

## 2. Vytvoření agenta a generování trasování

```powershell
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

```bash
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

`enable_tracing.py` (trasování na straně klienta, **ve verzi Preview**) nakonfiguruje exportér Azure Monitor, položí tři
otázky prostřednictvím koncového bodu Responses projektu a vypíše **ID trasování**. Požadavky musí procházet
koncovým bodem projektu s `agent_reference`, jinak je průběžné vyhodnocování neuvidí.
Výzvy a odpovědi se **ne** zaznamenávají, pokud nepředáte `--record-content`; používejte to pouze při vývoji.
`--entra-auth` exportuje pomocí vaší identity Entra namísto klíče řetězce připojení (neověřeno v živém prostředí).

Zobrazení telemetrie v Application Insights může trvat několik minut. Jednou počkejte a pak spusťte dotaz. Ihned po
připojení Application Insights může službě trvat několik minut, než do ní začne směrovat trasování na straně serveru:
při živé kontrole vytvořila první tři spuštění ihned po připojení pouze trasování na straně klienta a
pozdější spuštění vytvořila obě. Pokud trasování na straně serveru chybí, po krátké chvíli položte další otázky.

## 3. Dotazování na telemetrii pomocí KQL

```powershell
python lesson-12-production-monitoring/query_traces.py runs --limit 10
python lesson-12-production-monitoring/query_traces.py trace <trace-id>
python lesson-12-production-monitoring/query_traces.py latency --hours 24
python lesson-12-production-monitoring/query_traces.py errors --hours 24
python lesson-12-production-monitoring/query_traces.py tokens --hours 168 --input-price 1.25 --output-price 10
python lesson-12-production-monitoring/query_traces.py volume --hours 168
```

```bash
python lesson-12-production-monitoring/query_traces.py runs --limit 10
python lesson-12-production-monitoring/query_traces.py trace <trace-id>
python lesson-12-production-monitoring/query_traces.py latency --hours 24
python lesson-12-production-monitoring/query_traces.py errors --hours 24
python lesson-12-production-monitoring/query_traces.py tokens --hours 168 --input-price 1.25 --output-price 10
python lesson-12-production-monitoring/query_traces.py volume --hours 168
```

Výše uvedené ceny jsou zástupné hodnoty; použijte aktuální údaje ze stránky s cenami Foundry.
Trasování agentů se ukládá do tabulky `dependencies` . Pole použitá v dotazech, všechna pozorovaná při živém spuštění:

| Pole v `customDimensions` | Význam |
|---|---|
| `gen_ai.operation.name` | `invoke_agent`, `chat`, `execute_tool`, `create_conversation` |
| `gen_ai.agent.name`, `gen_ai.agent.version` | Který agent a verze vytvořily trasování |
| `gen_ai.request.model`, `gen_ai.response.model` | Požadovaný model a model, který odpověděl (odpověď obsahuje příponu s datem) |
| `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens` | Tokeny na volání modelu, v `chat` trasování |
| `gen_ai.conversation.id`, `gen_ai.response.id` | Propojení trasování s konverzací nebo odpovědí |

Dvě věci, které lidi často překvapí:

- **Každé spuštění se objeví dvakrát..** Služba vytváří `invoke_agent <name>:<version>` a při trasování na straně klienta také
  váš proces vytváří `invoke_agent <name>`. Trasování služby má `gen_ai.agent.version`; dotazy na spuštění, objem a
  chyby ponechávají pouze toto trasování, aby se každé spuštění započítalo jen jednou.
- **Názvy modelů obsahují příponu s datem** (například `gpt-5.1-2025-11-13`), proto seskupujte podle modelu, nikoli podle názvu nasazení.

Pozorováno při živém spuštění (3 otázky): `chat` p50 přibližně 1,7 s, služba `invoke_agent` p50 přibližně 2,5 s a
266 vstupních tokenů a 505 výstupních tokenů. Dotaz na chyby nevrátil žádné řádky, protože nedošlo k žádným selháním. Dotazy na selhání volání nástrojů
dotazy na selhání (`execute_tool`) jsou napsány stejně, ale nebyly **ověřeny v živém prostředí**: demo agent nemá žádné nástroje.

## 4. Vyhodnocení živého provozu pomocí průběžného vyhodnocování (ve verzi Preview)

```powershell
python lesson-12-production-monitoring/create_evaluation_rule.py evaluators
python lesson-12-production-monitoring/create_evaluation_rule.py continuous --sampling-rate 100 --max-hourly-runs 20
python lesson-12-production-monitoring/enable_tracing.py
python lesson-12-production-monitoring/create_evaluation_rule.py list
python lesson-12-production-monitoring/create_evaluation_rule.py results continuous --limit 5
python lesson-12-production-monitoring/create_evaluation_rule.py pause continuous
python lesson-12-production-monitoring/create_evaluation_rule.py resume continuous
```

```bash
python lesson-12-production-monitoring/create_evaluation_rule.py evaluators
python lesson-12-production-monitoring/create_evaluation_rule.py continuous --sampling-rate 100 --max-hourly-runs 20
python lesson-12-production-monitoring/enable_tracing.py
python lesson-12-production-monitoring/create_evaluation_rule.py list
python lesson-12-production-monitoring/create_evaluation_rule.py results continuous --limit 5
python lesson-12-production-monitoring/create_evaluation_rule.py pause continuous
python lesson-12-production-monitoring/create_evaluation_rule.py resume continuous
```

Pravidlo se spouští na základě `responseCompleted`, vzorkuje určité procento odpovědí (`--sampling-rate`) a omezuje náklady pomocí
`--max-hourly-runs` (výchozí limit služby je 100 spuštění za hodinu). Každá vzorkovaná odpověď se stane jedním vyhodnocovacím
spuštěním, které vyhodnotí evaluátory (výchozí: relevance, dodržení úlohy, násilí). V reálném provozu používejte nízkou míru vzorkování. Varianta
A `scheduled` varianta (`--interval-hours`, `--max-traces`) vyhodnocuje nedávná trasování podle časového plánu; je ve
**verzi Preview** a nebyla **ověřena v živém prostředí**.

Živý výsledek: tři odpovědi vytvořily tři dokončená spuštění. Nesouvisející požadavek, který agent správně
odmítl, získal u relevance skóre 1,0 a nesplnil tento práh. To připomíná, že než na základě selhání
začnete jednat, je třeba si je přečíst: odmítnutí může být správným chováním.

**Které rozhraní API??** Kurz používá `openai_client.evals.create` a také `project_client.evaluation_rules.create_or_update`
protože to je dnes uvedeno v dokumentaci stránky Learn o průběžném vyhodnocování. Sada OpenAI SDK vypíše zprávu
`DeprecationWarning` o zastarání rozhraní Evals API a Learn se o něm nezmiňuje. Před vytvořením řešení si stránku
znovu ověřte; tato lekce neodhadovala náhradní řešení.

## 5. Sledování živých protokolů pomocí `azd ai agent monitor`

U **hostovaného** agenta (z lekcí 4, 5 a 8) můžete streamovat protokoly kontejneru:

```powershell
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

```bash
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

U agenta s výzvou z této lekce to nefunguje. Příznaky byly ověřeny pro `azd ai agent monitor
--help` (azd agents 1.3.1) ale příkaz nebyl **ověřen v živém prostředí**.

## 6. Upozornění a řídicí panel (co dál)

Neověřeno v živém prostředí, kromě toho, že při vytvoření Application Insights vznikne také pravidlo *Detekce anomálií selhání* .
Karta Foundry **Vytváření > Agenti > Monitorování** zobrazuje opakovaná vyhodnocení, plánované red teaming (ve verzi Preview)
a upozornění na vyhodnocení (ve verzi Preview). Dalším krokem jsou pravidla upozornění Azure Monitoru nad vlastními dotazy KQL (například míra chyb vyšší než
určitý práh) ; vytvářejte je na základě dotazů v části `kql_queries.py`.

## Co je ověřeno

Ověřeno 10. prosince 2026 pomocí azd agents 1.3.1, azure-ai-projects 2.11.0,
azure-monitor-opentelemetry 1.8.12, azure-monitor-query 2.0.0 a openai 3.63.0 proti živému projektu:
vytváření prostředků, připojení projektu, `demo_agent.py create`, `enable_tracing.py`,
`query_traces.py` (`runs`, `volume` a `errors` s konečným filtrem na `gen_ai.agent.version`, kontrolováno
proti nezpracovanému počtu obou typů trasování; `trace`, `latency` a `tokens` při dřívějším spuštění),
`create_evaluation_rule.py` (evaluators, continuous, list, results, pause, resume, delete) a úklid.
Dotaz `errors` nevrátil žádné řádky, protože nedošlo k žádným selháním, takže cesta pro případ selhání nebyla v živém prostředí ověřena.
**Neověřeno v živém prostředí:** plánované pravidlo, `--entra-auth`, `--record-content`, `azd ai agent monitor`,
dotazy na selhání volání nástrojů, pravidla upozornění a zobrazení na portálu. Offline testy v
`tests/test_production_monitoring.py` nevyžadují síťové připojení.

## Úklid

Odstraňujte v tomto pořadí. Nejprve plánovaná pravidla, aby přestala generovat náklady:

```powershell
python lesson-12-production-monitoring/create_evaluation_rule.py delete continuous
python lesson-12-production-monitoring/demo_agent.py delete
az rest --method delete --url "https://management.azure.com<project-resource-id>/connections/<connection-name>?api-version=2025-06-01"
az resource delete --resource-group <rg> --name "Failure Anomalies - <app-insights>" --resource-type microsoft.alertsmanagement/smartDetectorAlertRules
az monitor app-insights component delete -g <rg> -a <app-insights>
az monitor log-analytics workspace delete -g <rg> -n <workspace> --yes --force true
```

```bash
python lesson-12-production-monitoring/create_evaluation_rule.py delete continuous
python lesson-12-production-monitoring/demo_agent.py delete
az rest --method delete --url "https://management.azure.com<project-resource-id>/connections/<connection-name>?api-version=2025-06-01"
az resource delete --resource-group <rg> --name "Failure Anomalies - <app-insights>" --resource-type microsoft.alertsmanagement/smartDetectorAlertRules
az monitor app-insights component delete -g <rg> -a <app-insights>
az monitor log-analytics workspace delete -g <rg> -n <workspace> --yes --force true
```

## Řešení potíží

| Příznak | Oprava |
|---|---|
| Dotazy nevracejí žádné řádky | Počkejte několik minut po spuštění; ověřte časové rozmezí a `MONITORED_AGENT_NAME`. |
| `Failed to invoke the Azure CLI` | Pomalý počítač; nastavte `AZURE_CLI_TOKEN_TIMEOUT=600`. |
| Vyhodnocovací spuštění končí jako neúspěšná | Volejte agenta prostřednictvím koncového bodu Responses projektu s `agent_reference`. |
| Pravidlo vyhodnocování je zamítnuto | Udělení role spravované identitě projektu **Uživatel Foundry** v prostředku Foundry. |
| Dotaz je zakázán | Přidejte roli **Čtenář Log Analytics** (a Čtenář privilegovaných monitorovacích dat pro chráněné tabulky). |
| HTTP 429 z rozhraní API pro dotazy | Pomocná funkce čeká a opakuje pokus; zmenšete časové rozmezí. |
| Počty se zdají být zdvojené | Započítáváte trasování klienta i služby; filtrujte podle `gen_ai.agent.version`. |

## Zdroje

- [Nastavení trasování pro agenty Foundry](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-setup)
- [Trasování na straně klienta (ve verzi Preview)](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-client-side)
- [Průběžné a plánované vyhodnocování (ve verzi Preview)](https://learn.microsoft.com/azure/foundry/observability/how-to/continuous-scheduled-evaluation)
- [Řídicí panel monitorování agentů](https://learn.microsoft.com/azure/foundry/observability/how-to/how-to-monitor-agents-dashboard)

## Další kroky

- Pomocí těchto signálů vylepšete agenta v [lekci 9](../../../lesson-9-agent-optimizer).
- Podmiňte vydání vyhodnocováním a bezpečně nasazujte v [lekci 13](../../../lesson-13-agent-cicd).
- Plánujte opakovaná spuštění nebo spuštění na základě událostí pomocí [Lekce 10: rutiny](../lesson-10-routines/README.md) (ve verzi Preview).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Prohlášení o omezení odpovědnosti**:
Tento dokument byl přeložen pomocí AI překladatelské služby [Co-op Translator](https://github.com/Azure/co-op-translator). Přestože usilujeme o co největší přesnost, mějte prosím na paměti, že automatizované překlady mohou obsahovat chyby nebo nepřesnosti. Originální dokument v jeho mateřském jazyce by měl být považován za autoritativní zdroj. Pro kritické informace se doporučuje profesionální lidský překlad. Nejsme odpovědní za jakékoli nedorozumění nebo nesprávné interpretace vzniklé použitím tohoto překladu.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->