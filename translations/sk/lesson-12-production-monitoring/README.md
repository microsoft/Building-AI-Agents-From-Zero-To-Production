# Lekcia 12: Monitorovanie agentov v produkcii (sledovanie, KQL, priebežné vyhodnocovanie)

> **Stav:** skontrolované 10. decembra 2026. Serverové sledovanie je všeobecne dostupné; klientske
> sledovanie, priebežné vyhodnocovanie a upozornenia vyhodnocovania sú **(vo verzii Preview)**. Kroky, ktoré sa vykonali
> v živom projekte Microsoft Foundry, sú uvedené v časti **Čo je overené**.

[Lekcia 3](../lesson-3-agent-evals/README.md) vás naučila vyhodnocovať agenta pred spustením a
predstavila pozorovateľnosť. Táto lekcia sa zameriava na obdobie **po spustení**: zistíte, čo skutoční používatelia
zažívajú, aká je rýchlosť a cena a či sa kvalita zhoršuje, bez ručného čítania protokolov.

## Čo sa naučíte

- Pripojiť prostriedok **Application Insights** založený na pracovnom priestore k projektu Foundry, aby sa pri každom spustení agenta vytvárali sledovania.
- Pridať **klientske sledovanie** (vo verzii Preview) aby váš vlastný kód a spustenie agenta zdieľali jedno ID sledovania.
- Dotazovať sa na telemetriu pomocou **KQL**: najnovšie spustenia, percentily latencie, mieru chýb, využitie tokenov a náklady.
- Pripojiť pravidlo **priebežného vyhodnocovania** (vo verzii Preview) aby sa vzorka živých odpovedí automaticky ohodnotila, a potom si pozrieť skóre.
- Zistiť, čo `azd ai agent monitor` robí (iba pri hostovaných agentoch) a akú úlohu majú upozornenia.

## Predpoklady

- Dokončené lekcie 1 – 3; projekt Microsoft Foundry s `gpt-5.1` nasadením; `az login` dokončené.
- Python 3.12+ a `pip install -r requirements.txt` v koreňovom priečinku úložiska, ako aj
  `pip install -r lesson-12-production-monitoring/requirements.txt`.
- Oprávnenie vytvoriť prostriedok Application Insights a pracovný priestor Log Analytics, **Log Analytics Reader**
  na spúšťanie dotazov a **Foundry User** pre spravovanú identitu projektu (potrebné pre pravidlá vyhodnocovania).
- `cp lesson-12-production-monitoring/.env.example lesson-12-production-monitoring/.env` a vyplnenie zástupných hodnôt.

## 1. Pripojenie Application Insights k projektu

Vytvorte pracovný priestor Log Analytics a prostriedok Application Insights založený na pracovnom priestore a potom ich pripojte:
na portáli Foundry vyberte **Prevádzka > Správa** (alebo **Vytvoriť > Agenti > Sledovania**) a **Pripojiť** prostriedok
Application Insights. Sledovania výziev a hostovaných agentov na strane servera potom prúdia automaticky;
nemusíte pridávať žiadny kód.

Na portáli sa to vykoná jediným kliknutím. Ak to chcete skriptovať, vytvorte prostriedky pomocou `az`, potom pridajte k projektu
pripojenie kategórie `AppInsights` (pripojenie je v ARM podriadené projektu):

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

Vložte reťazec pripojenia do `.env` ako `APPLICATIONINSIGHTS_CONNECTION_STRING` a ID ARM komponentu ako
`APPINSIGHTS_RESOURCE_ID`. Vytvorením prostriedku App Insights sa v skupine prostriedkov vytvorí aj pravidlo upozornenia *Failure Anomalies* inteligentného detektora
; nezabudnite naň v časti [Vyčistenie](#clean-up).

## 2. Vytvorenie agenta a generovanie sledovaní

```powershell
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

```bash
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

`enable_tracing.py` (klientske sledovanie **vo verzii Preview**) konfiguruje exportér Azure Monitor, odošle tri
otázky cez koncový bod Responses projektu a vypíše **ID sledovania**. Požiadavky musia smerovať cez
koncový bod projektu s `agent_reference`, inak ich priebežné vyhodnocovanie neuvidí.
Výzvy a odpovede sa **nezaznamenávajú** pokiaľ neodovzdáte `--record-content`; používajte ho iba pri vývoji.
`--entra-auth` exportuje pomocou vašej identity Entra namiesto kľúča reťazca pripojenia (nebolo overené naživo).

Zobrazenie telemetrie v Application Insights trvá niekoľko minút. Raz počkajte a potom spustite dotaz. Hneď po
pripojení Application Insights môže službe trvať niekoľko minút, kým doň začne smerovať rozsahy na strane servera:
pri živej kontrole prvé tri spustenia odoslané hneď po pripojení vytvorili iba klientske rozsahy a
neskoršie spustenia vytvorili oboje. Ak rozsahy na strane servera chýbajú, po krátkom čakaní odošlite ďalšie otázky.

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
Rozsahy agenta sa ukladajú do tabuľky `dependencies` . Polia používané v dotazoch, ktoré boli všetky pozorované pri živom spustení:

| Pole v `customDimensions` | Význam |
|---|---|
| `gen_ai.operation.name` | `invoke_agent`, `chat`, `execute_tool`, `create_conversation` |
| `gen_ai.agent.name`, `gen_ai.agent.version` | Ktorý agent a verzia vytvorili rozsah |
| `gen_ai.request.model`, `gen_ai.response.model` | Požadovaný model a model, ktorý odpovedal (odpoveď obsahuje dátumovú príponu) |
| `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens` | Tokeny na jedno volanie modelu v `chat` rozsahoch |
| `gen_ai.conversation.id`, `gen_ai.response.id` | Prepojenie sledovania s konverzáciou alebo odpoveďou |

Dve veci, ktoré ľudí prekvapujú:

- **Každé spustenie sa zobrazí dvakrát.** Služba vytvára `invoke_agent <name>:<version>` a pri klientskom sledovaní
  váš proces vytvára `invoke_agent <name>`. Rozsah služby má `gen_ai.agent.version`; dotazy na spustenia, objem a
  chyby ponechávajú iba tento rozsah, takže sa každé spustenie započíta len raz.
- **Názvy modelov obsahujú dátumovú príponu** (napríklad `gpt-5.1-2025-11-13`), preto zoskupujte podľa modelu, nie podľa názvu nasadenia.

Pozorované pri živom spustení (3 otázky): `chat` p50 približne 1,7 s, služba `invoke_agent` p50 približne 2,5 s a
266 vstupných a 505 výstupných tokenov. Dotaz na chyby nevrátil žiadne riadky, pretože nedošlo k žiadnemu zlyhaniu. Dotazy na zlyhania volaní nástrojov
na zlyhania (`execute_tool`) sa píšu rovnako, ale **neboli overené naživo**: demonštračný agent nemá žiadne nástroje.

## 4. Vyhodnocovanie živej prevádzky pomocou priebežného vyhodnocovania (vo verzii Preview)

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
`--max-hourly-runs` (predvolené nastavenie služby je 100 spustení za hodinu). Každá vzorkovaná odpoveď sa stane jedným vyhodnocovacím
spustením, ktoré ohodnotia hodnotitelia (predvolene: relevantnosť, dodržanie úlohy, násilie). V živej prevádzke používajte nízku mieru
vzorkovania. Variant `scheduled` variant (`--interval-hours`, `--max-traces`) pravidelne vyhodnocuje najnovšie sledovania; ide o funkciu
**vo verzii Preview** a nebola **overená naživo**.

Výsledok naživo: tri odpovede vytvorili tri dokončené spustenia. Nesúvisiacu požiadavku, ktorú agent správne
odmietol, systém ohodnotil známkou 1,0 z hľadiska relevantnosti a táto požiadavka nesplnila prah. To pripomína, že pred
konaním treba skontrolovať zlyhania: odmietnutie môže byť správnym správaním.

**Ktoré rozhranie API?** Kurz používa `openai_client.evals.create` spolu s `project_client.evaluation_rules.create_or_update`
pretože práve to v súčasnosti dokumentuje stránka Learn o priebežnom vyhodnocovaní. Súprava SDK OpenAI vypíše
`DeprecationWarning` informáciu, že rozhranie API Evals je zastarané, a Learn ho nespomína. Pred vytvorením riešenia si stránku
znova overte; táto lekcia nebude hádať, čo ho nahradí.

## 5. Sledovanie živých protokolov pomocou `azd ai agent monitor`

Pri **hostovanom** agentovi (v lekciách 4, 5 a 8) môžete streamovať protokoly kontajnera:

```powershell
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

```bash
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

V prípade agenta s výzvami z tejto lekcie to nefunguje. Príznaky boli overené pomocou `azd ai agent monitor
--help` (azd agents 1.3.1) ale príkaz nebol **overený naživo**.

## 6. Upozornenia a tabuľa (čo ďalej)

Neoverené naživo, s výnimkou toho, že vytvorením Application Insights sa vytvorí aj pravidlo upozornenia *Failure Anomalies* .
Karta Foundry **Vytvoriť > Agenti > Monitorovanie** zobrazuje opakované vyhodnocovania a plánované red teamingy (vo verzii Preview)
a upozornenia vyhodnocovania (vo verzii Preview). Pravidlá upozornení Azure Monitor založené na vašom vlastnom KQL, (napríklad miera chýb nad
prahovou hodnotou,) sú ďalším krokom; vytvorte ich z dotazov v časti `kql_queries.py`.

## Čo je overené

Overené 10. decembra 2026 pomocou azd agents 1.3.1, azure-ai-projects 2.11.0,
azure-monitor-opentelemetry 1.8.12, azure-monitor-query 2.0.0 a openai 3.63.0 v živom projekte:
vytvorenie prostriedkov, pripojenia projektu, `demo_agent.py create`, `enable_tracing.py`,
`query_traces.py` (`runs`, `volume` a `errors` s konečným filtrom na `gen_ai.agent.version`, skontrolované
v porovnaní so surovým počtom oboch typov rozsahov; `trace`, `latency` a `tokens` pri skoršom spustení),
`create_evaluation_rule.py` (evaluators, continuous, list, results, pause, resume, delete) a vyčistenie.
Dotaz `errors` nevrátil žiadne riadky, pretože nedošlo k žiadnemu zlyhaniu, takže cesta zlyhania sa naživo neotestovala.
**Neoverené naživo:** plánované pravidlo, `--entra-auth`, `--record-content`, `azd ai agent monitor`,
dotazy na zlyhania volaní nástrojov, pravidlá upozornení a zobrazenia na portáli. Offline testy v
`tests/test_production_monitoring.py` nevyžadujú sieťové pripojenie.

## Vyčistenie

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

| Príznak | Oprava |
|---|---|
| Dotazy nevracajú žiadne riadky | Počkajte niekoľko minút po spustení; skontrolujte časové obdobie a `MONITORED_AGENT_NAME`. |
| `Failed to invoke the Azure CLI` | Pomalý počítač; nastavte `AZURE_CLI_TOKEN_TIMEOUT=600`. |
| Vyhodnocovacie spustenia končia neúspešne | Zavolajte agenta cez koncový bod Responses projektu s `agent_reference`. |
| Pravidlo vyhodnocovania je zamietnuté | Udeľte spravovanej identite projektu rolu **Foundry User** pre prostriedok Foundry. |
| Dotaz je zakázaný | Pridajte rolu **Log Analytics Reader** (a Privileged Monitoring Data Reader pre chránené tabuľky). |
| HTTP 429 z rozhrania API dotazov | Pomocný nástroj čaká a opakuje pokusy; zmenšite časové obdobie. |
| Počty vyzerajú zdvojené | Počítate klientske aj serverové rozsahy; filtrujte podľa `gen_ai.agent.version`. |

## Zdroje

- [Nastavenie sledovania pre agentov Foundry](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-setup)
- [Klientske sledovanie (vo verzii Preview)](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-client-side)
- [Priebežné a plánované vyhodnocovanie (vo verzii Preview)](https://learn.microsoft.com/azure/foundry/observability/how-to/continuous-scheduled-evaluation)
- [Tabuľa na monitorovanie agentov](https://learn.microsoft.com/azure/foundry/observability/how-to/how-to-monitor-agents-dashboard)

## Ďalšie kroky

- Použite tieto signály na zlepšenie agenta v [Lekcii 9](../../../lesson-9-agent-optimizer).
- Kontrolujte vydania pomocou vyhodnocovaní a bezpečne ich nasadzujte v [Lekcii 13](../../../lesson-13-agent-cicd).
- Plánujte opakované alebo spúšťané udalosťou behy pomocou [Lekcia 10: rutiny](../lesson-10-routines/README.md) (vo verzii Preview).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Vyhlásenie o zodpovednosti**:
Tento dokument bol preložený pomocou AI prekladateľskej služby [Co-op Translator](https://github.com/Azure/co-op-translator). Hoci sa snažíme o presnosť, vezmite prosím na vedomie, že automatické preklady môžu obsahovať chyby alebo nepresnosti. Pôvodný dokument v jeho natívnom jazyku by mal byť považovaný za autoritatívny zdroj. Pre kritické informácie sa odporúča profesionálny ľudský preklad. Nie sme zodpovední za žiadne nedorozumenia alebo nesprávne interpretácie vyplývajúce z použitia tohto prekladu.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->