# Lekcia 12: Monitorovanie agentov v produkcii (trasovanie, KQL, priebežné vyhodnocovanie)

> **Stav:** overené 10. decembra 2026. Trasovanie na strane servera je všeobecne dostupné; trasovanie na strane klienta
> trasovanie, priebežné vyhodnocovanie a upozornenia na vyhodnotenie sú vo **(verejnej ukážke)**. Kroky, ktoré sa vykonali
> voči aktívnemu projektu Microsoft Foundry, sú uvedené v časti **Čo je overené**.

[Lekcia 3](../lesson-3-agent-evals/README.md) vás naučila vyhodnotiť agenta pred jeho spustením a
predstavila pozorovateľnosť. Táto lekcia sa venuje tomu, čo sa deje **po spustení**: zistíte, čo skutoční používatelia
zažívajú, aká je rýchlosť a cena a či sa kvalita zhoršuje — bez ručného čítania protokolov.

## Čo sa naučíte

- Pripojiť zdroj **Application Insights** založený na pracovnom priestore k projektu Foundry, aby každé spustenie agenta vytváralo trasovania.
- Pridať **trasovanie na strane klienta** (vo verejnej ukážke) aby váš vlastný kód a spustenie agenta zdieľali rovnaké ID trasovania.
- Pomocou **KQL**: sa dotazovať na telemetriu: nedávne spustenia, percentily latencie, mieru chýb, využitie tokenov a náklady.
- Pripojiť pravidlo **priebežného vyhodnocovania** (vo verejnej ukážke) na automatické vyhodnocovanie vzorky živých odpovedí a potom si pozrieť skóre.
- Zistiť, čo `azd ai agent monitor` robí (iba hostované agenty) a akú úlohu majú upozornenia.

## Požiadavky

- Dokončené lekcie 1 – 3; projekt Microsoft Foundry s `gpt-5.1` nasadením; `az login` hotovo.
- Python 3.12+ a `pip install -r requirements.txt` v koreňovom adresári úložiska, ako aj
  `pip install -r lesson-12-production-monitoring/requirements.txt`.
- oprávnenia na vytvorenie zdroja Application Insights a pracovného priestoru Log Analytics, **Log Analytics Reader**
  na spúšťanie dotazov a **Foundry User** pre spravovanú identitu projektu (potrebnú pre pravidlá vyhodnocovania).
- `cp lesson-12-production-monitoring/.env.example lesson-12-production-monitoring/.env` a vyplnenie zástupných hodnôt.

## 1. Pripojenie Application Insights k projektu

Vytvorte pracovný priestor Log Analytics a zdroj Application Insights založený na pracovnom priestore a potom ich pripojte:
na portáli Foundry vyberte **Prevádzka > Správa** (alebo **Vytvoriť > Agenti > Trasovania**) a **Pripojiť** zdroj
Application Insights. Trasovania na strane servera pre agentov s promptmi a hostovaných agentov potom prúdia automaticky;
nemusíte pridávať žiadny kód.

Na portáli to možno urobiť jediným kliknutím. Ak chcete operáciu skriptovať, vytvorte zdroje pomocou `az`a potom pridajte k projektu pripojenie
kategórie `AppInsights` (pripojenie je v ARM podriadené projektu):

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

Vložte pripojovací reťazec do `.env` ako `APPLICATIONINSIGHTS_CONNECTION_STRING` a ID ARM komponentu ako
`APPINSIGHTS_RESOURCE_ID`. Vytvorením zdroja App Insights sa v skupine prostriedkov vytvorí aj pravidlo upozornenia inteligentného detektora *Failure Anomalies* ; nezabudnite ho pri
pravidle upozornenia v skupine prostriedkov; nezabudnite ho pri [Čistenie](#clean-up).

## 2. Vytvorenie agenta a odosielanie trasovaní

```powershell
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

```bash
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

`enable_tracing.py` (trasovanie na strane klienta, **vo verejnej ukážke**) konfiguruje exportér Azure Monitor, položí tri
otázky prostredníctvom koncového bodu Responses projektu a vypíše **ID trasovania**. Požiadavky musia prechádzať cez
koncový bod projektu s `agent_reference`, inak ich priebežné vyhodnocovanie neuvidí.
Prompty a odpovede sa **nezaznamenávajú** pokiaľ neodovzdáte `--record-content`; používajte to iba pri vývoji.
`--entra-auth` exportuje pomocou vašej identity Entra namiesto kľúča pripojovacieho reťazca (nebolo overené v živej prevádzke).

Telemetria sa v Application Insights zobrazí až o niekoľko minút. Raz počkajte a potom spustite dotaz. Hneď po
pripojení Application Insights môže službe trvať niekoľko minút, kým doň začne smerovať úseky na strane servera:
pri živom overení prvé tri spustenia odoslané hneď po pripojení vytvorili iba úseky na strane klienta a
neskoršie odoslané spustenia vytvorili oba druhy. Ak úseky na strane servera chýbajú, po krátkom čase odošlite ďalšie otázky.

## 3. Dotazovanie na telemetriu pomocou KQL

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

Uvedené ceny sú zástupné hodnoty; použite aktuálne údaje zo stránky s cenami Foundry.
Úseky agenta sa ukladajú do tabuľky `dependencies` . Polia používané dotazmi, ktoré sa všetky pozorovali pri živom spustení:

| Pole v `customDimensions` | Význam |
|---|---|
| `gen_ai.operation.name` | `invoke_agent`, `chat`, `execute_tool`, `create_conversation` |
| `gen_ai.agent.name`, `gen_ai.agent.version` | Ktorý agent a verzia vytvorili úsek |
| `gen_ai.request.model`, `gen_ai.response.model` | Požadovaný model a model, ktorý odpovedal (odpoveď obsahuje dátumovú príponu) |
| `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens` | Tokeny na jedno volanie modelu v `chat` úsekoch |
| `gen_ai.conversation.id`, `gen_ai.response.id` | Prepojenie trasovania s konverzáciou alebo odpoveďou |

Dve veci, ktoré ľudí prekvapia:

- **Každé spustenie sa zobrazí dvakrát.** Služba vytvorí `invoke_agent <name>:<version>` a pri trasovaní na strane klienta aj
  váš proces vytvorí `invoke_agent <name>`. Úsek služby obsahuje `gen_ai.agent.version`; dotazy na spustenia, objem a
  chyby ponechávajú iba tento úsek, takže každé spustenie sa započíta raz.
- **Názvy modelov obsahujú dátumovú príponu** (napríklad `gpt-5.1-2025-11-13`), preto zoskupujte podľa modelu, nie podľa názvu nasadenia.

Pozorované pri živom spustení (3 otázky): `chat` p50 približne 1,7 s, služba `invoke_agent` p50 približne 2,5 s a
266 vstupných a 505 výstupných tokenov. Dotaz na chyby nevrátil žiadne riadky, pretože nič nezlyhalo. Dotazy na zlyhania volaní nástrojov
Dotazy na zlyhania volaní nástrojov (`execute_tool`) sa píšu rovnakým spôsobom, ale neboli **overené v živej prevádzke**: demo agent nemá žiadne nástroje.

## 4. Vyhodnocovanie živej prevádzky pomocou priebežného vyhodnocovania (vo verejnej ukážke)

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

Pravidlo sa spúšťa pri `responseCompleted`, vzorkuje určité percento odpovedí (`--sampling-rate`) a obmedzuje náklady pomocou
`--max-hourly-runs` (predvolená hodnota služby je 100 spustení za hodinu). Každá vzorkovaná odpoveď sa stane jedným spustením vyhodnocovania
vyhodnoteným hodnotiteľmi (predvolene: relevantnosť, dodržiavanie úlohy, násilie). V reálnej
prevádzke používajte nízku mieru vzorkovania. Variant `scheduled` variant (`--interval-hours`, `--max-traces`) pravidelne vyhodnocuje nedávne trasovania; je
**vo verejnej ukážke** a **nebol overený v živej prevádzke**.

Výsledok zo živej prevádzky: tri odpovede vytvorili tri dokončené spustenia. Požiadavka nesúvisiaca s témou, ktorú agent správne
odmietol, získala v oblasti relevantnosti skóre 1,0 a nesplnila danú hranicu. Pripomína to, že pred konaním na základe zlyhaní si ich treba prečítať:
odmietnutie môže byť správnym správaním.

**Ktoré API??** Kurz používa `openai_client.evals.create` spolu s `project_client.evaluation_rules.create_or_update`
, pretože to je API, ktoré dnes dokumentuje stránka Learn o priebežnom vyhodnocovaní. OpenAI SDK vypíše upozornenie,
`DeprecationWarning` že rozhranie Evals API je zastarané, a Learn ho nespomína. Predtým, než na tom začnete stavať, si stránku
znova overte; táto lekcia nebude hádať, čím ho nahradiť.

## 5. Sledovanie živých protokolov pomocou `azd ai agent monitor`

V prípade **hostovaného** agenta (z lekcií 4, 5 a 8) môžete streamovať protokoly kontajnera:

```powershell
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

```bash
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

V prípade promptového agenta z tejto lekcie to nefunguje. Príznaky boli overené pre `azd ai agent monitor
--help` (azd agents 1.3.1) , ale príkaz nebol **overený v živej prevádzke**.

## 6. Upozornenia a informačný panel (čo ďalej)

Nebolo overené v živej prevádzke; výnimkou je, že vytvorením Application Insights sa vytvorí aj pravidlo upozornenia *Failure Anomalies* .
Karta Foundry **Vytvoriť > Agenti > Monitorovanie** zobrazuje opakované vyhodnocovania a plánované red teamingové testy (vo verejnej ukážke)
a upozornenia na vyhodnotenie (vo verejnej ukážke). Ďalším krokom sú pravidlá upozornení Azure Monitor nad vlastným KQL (napríklad miera chýb vyššia ako
určená hranica) ; vytvorte ich pomocou dotazov v časti `kql_queries.py`.

## Čo je overené

Overené 10. decembra 2026 pomocou azd agents 1.3.1, azure-ai-projects 2.11.0,
azure-monitor-opentelemetry 1.8.12, azure-monitor-query 2.0.0 a openai 3.63.0 voči aktívnemu projektu:
vytvorenie prostriedkov, pripojenia k projektu, `demo_agent.py create`, `enable_tracing.py`,
`query_traces.py` (`runs`, `volume` a `errors` s konečným filtrom na `gen_ai.agent.version`, overené
oproti nespracovanému počtu oboch druhov úsekov; `trace`, `latency` a `tokens` pri skoršom spustení),
`create_evaluation_rule.py` (hodnotitelia, continuous, list, results, pause, resume, delete) a čistenie.
Dotaz `errors` nevrátil žiadne riadky, pretože nič nezlyhalo, takže cesta pri zlyhaní nebola overená v živej prevádzke.
**Neoverené v živej prevádzke:** plánované pravidlo, `--entra-auth`, `--record-content`, `azd ai agent monitor`,
dotazy na zlyhania volaní nástrojov, pravidlá upozornení a zobrazenia na portáli. Offline testy v
`tests/test_production_monitoring.py` nevyžadujú sieťové pripojenie.

## Čistenie

Odstráňte položky v tomto poradí. Najskôr plánované pravidlá, aby sa za ne prestalo účtovať:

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

## Riešenie problémov

| Príznak | Riešenie |
|---|---|
| Dotazy nevracajú žiadne riadky | Počkajte niekoľko minút po spustení; skontrolujte časové obdobie a `MONITORED_AGENT_NAME`. |
| `Failed to invoke the Azure CLI` | Pomalý počítač; nastavte `AZURE_CLI_TOKEN_TIMEOUT=600`. |
| Spustenia vyhodnocovania končia neúspešne | Volajte agenta cez koncový bod Responses projektu s `agent_reference`. |
| Prístup k pravidlu vyhodnocovania bol zamietnutý | Priraďte spravovanej identite projektu rolu **Foundry User** v prostriedku Foundry. |
| Dotaz je zakázaný | Pridajte rolu **Log Analytics Reader** (a Privileged Monitoring Data Reader pre chránené tabuľky). |
| HTTP 429 z rozhrania API dotazov | Pomocná funkcia čaká a opakuje pokus; skráťte časové obdobie. |
| Počty vyzerajú zdvojené | Počítate úseky klienta aj služby; filtrujte podľa `gen_ai.agent.version`. |

## Zdroje

- [Nastavenie trasovania pre agentov Foundry](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-setup)
- [Trasovanie na strane klienta (vo verejnej ukážke)](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-client-side)
- [Priebežné a plánované vyhodnocovanie (vo verejnej ukážke)](https://learn.microsoft.com/azure/foundry/observability/how-to/continuous-scheduled-evaluation)
- [Informačný panel na monitorovanie agentov](https://learn.microsoft.com/azure/foundry/observability/how-to/how-to-monitor-agents-dashboard)

## Ďalšie kroky

- Použite tieto signály na zlepšenie agenta v [Lekcii 9](../../../lesson-9-agent-optimizer).
- Podmieňte vydania výsledkami vyhodnocovania a bezpečne ich nasadzujte v [Lekcii 13](../../../lesson-13-agent-cicd).
- Plánujte opakované alebo udalosťou spúšťané behy pomocou [Lekcia 10: rutiny](../lesson-10-routines/README.md) (vo verejnej ukážke).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Vyhlásenie o zodpovednosti**:
Tento dokument bol preložený pomocou AI prekladateľskej služby [Co-op Translator](https://github.com/Azure/co-op-translator). Hoci sa snažíme o presnosť, vezmite prosím na vedomie, že automatické preklady môžu obsahovať chyby alebo nepresnosti. Pôvodný dokument v jeho natívnom jazyku by mal byť považovaný za autoritatívny zdroj. Pre kritické informácie sa odporúča profesionálny ľudský preklad. Nie sme zodpovední za žiadne nedorozumenia alebo nesprávne interpretácie vyplývajúce z použitia tohto prekladu.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->