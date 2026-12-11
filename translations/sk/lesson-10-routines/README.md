# Lekcia 10: Spúšťanie agentov podľa plánu alebo udalosti pomocou rutín (ukážka)

> **Ukážka.** Rutiny a `azd ai routine` rozšírenie sú vo verejnej ukážke a môžu sa zmeniť. Táto lekcia bola overená podľa Microsoft Learn a fungujúcej služby 10. decembra 2026 (`azure.ai.routines` 1.0.0, `azure-ai-projects` 2.11.0).

Doteraz ste každé spustenie agenta začínali sami. Rutina **rutina** umožňuje Microsoft Foundry spustiť agenta, keď sa aktivuje spúšťač: v určenom čase, podľa plánu cron alebo po prijatí udalosti. V tejto lekcii vytvoríte jednoduchého agenta na prípravu súhrnu standupu, spustíte ho pomocou jednorazovej rutiny a rutiny cron, prezriete si spustenia a všetko odstránite.

## Čo bolo overené

| Časť | Stav |
|------|--------|
| Offline testy (`tests/test_routines.py`): schéma YAML, minimálny interval cron, pomocná logika, príkazy v README, žiadne identifikátory | Lokálne úspešné; CI ich spúšťa pri každej žiadosti o zlúčenie |
| Vytvorenie agenta a rutín pomocou Python SDK; jednorazová rutina a `*/5` rutina cron sa obe spustili a dokončili; `enable`, `disable`, `dispatch`, `list`, `delete` | Živé spustenie 10. decembra 2026 |
| `azd ai routine create --file`, `show`, `delete` | Živé spustenie. `list` vrátilo „Nenašli sa žiadne rutiny“, hoci rutiny existovali; použite SDK `list` (pozrite si [Riešenie problémov](#troubleshooting)) |
| Čítanie odpovede agenta pri spustení rutiny | **Neoverené.** Záznam spustenia obsahuje `response_id`, ale pri našom teste vrátilo načítanie cez Responses API chybu 404 |
| Spúšťače udalostí (`github_issue`Teams `custom`) | **Nespustené.** Vyžadujú pripojenie GitHub alebo Teams; sú opísané iba na základe Learn |
| `azd ai routine update`, a `create` s `--trigger/--at/--time-zone` príznakmi | **Živo nespustené** |

## Ciele vzdelávania

- Vysvetliť, čo je rutina a čo nie je.
- Vybrať spúšťač (jednorazový, opakovaný, udalosť) a dodržať jeho obmedzenia.
- Zapísať rutinu do súboru YAML alebo ju vytvoriť z príkazového riadka či pomocou Pythonu.
- Čítať históriu spustení, pozastaviť rutinu a **odstrániť ju** aby prestala spotrebúvať tokeny.

## Požiadavky

- Lekcie 1 – 2 (agent s výzvou) a v prípade hostovaného scenára aj [Lekcia 4](../lesson-4-agentdeployment/README.md) a [Lekcia 5](../lesson-5-hosted-agents-production/README.md).
- Projekt Microsoft Foundry s `gpt-5.1` nasadením v [podporovanej oblasti](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines) (nie UK West, Switzerland West, Japan West, UAE North ani Norway East).
- Rola **Foundry User** alebo vyššia (alebo vyššia) v projekte.
- Python 3.12+, Azure CLI (`az login`) a Azure Developer CLI (`azd`) s rozšírením routines: `azd ext install azure.ai.routines`.

> **Náklady.** Rutina sa spúšťa opakovane a pri každom spustení sa spustí model, kým ju neodstránite. Odstráňte každú vytvorenú rutinu. Sekcia [Čistenie](#clean-up) má byť medzi prvými vecami, na ktoré myslíte, nie poslednými.

## 1. Čo je rutina

Rutina je uložené pravidlo: **jeden spúšťač** plus **jedna akcia**. Keď sa spúšťač aktivuje, Foundry zavolá vášho agenta so vstupom, ktorý ste uložili. Rutina nie je:

| Nie je to | Prečo |
|-----------|-----|
| Volanie [A2A](../lesson-7-multi-agent-a2a/README.md) volanie | A2A je situácia, keď jeden agent zavolá druhého a čaká. Rutina nemá volajúceho: neskôr ním bude platforma. |
| Úloha CI alebo cron vo vašom počítači | Spúšťa sa vo Foundry s identitou agenta, aj keď je váš notebook vypnutý. |
| Vlastná slučka hostovaného agenta | Hostovaný agent spustí váš kód, keď je zavolaný. Rutina rozhoduje, *kedy* ho zavolať. Nástroj pripomenutí, dostupný iba pre hostovaných agentov, umožňuje agentovi naplánovať si spustenie samostatne. |

### Spúšťače

| Spúšťač `type` | Spustí sa | Obmedzenia |
|----------------|-------|--------|
| `schedule` | Podľa výrazu cron s 5 poľami | Medzi spusteniami musí byť aspoň 5 minút (služba odmietne `*/2 * * * *`); `time_zone` požadovaný (názov IANA alebo Windows) |
| `timer` | Raz, v čase ISO 8601 s posunom UTC | Jednorazové spustenie; neopakuje sa |
| `github_issue` | Pri otvorení alebo zatvorení problému | Vyžaduje pripojenie GitHub, vlastníka, úložisko a `issue_event` |
| `custom` (Teams) | Pri novej správe v kanáli | Vyžaduje pripojenie Teams a podrobnosti o kanáli |

### Akcia, vstup a identita

- Akcia je `invoke_agent_responses_api` (protokol Responses) alebo `invoke_agent_invocations_api`. Cieľ pomenujte presne jedným z týchto názvov: `agent_name` alebo `agent_endpoint_id`. Fungujú agenti s výzvou a hostovaní agenti; agenti pracovných postupov nie.
- `input` je to, čo agent dostane. Pri spúšťačoch udalostí ho nahradí obsah udalosti.
- Rutina sa predvolene spúšťa pod identitou **agenta**. `authorization.identity: creator` spustí ju ako vy, ale túto možnosť môžete nastaviť iba pri vytváraní rutiny.
- Neúspešné odoslania sa opakujú (najviac 5-krát). Spustenie sa označí ako dokončené, keď koncový bod agenta prijme volanie so stavom 2xx, nie keď agent dokončí svoju prácu.

### Súbor YAML alebo príkazový riadok?

| Použite | Keď |
|-----|------|
| Súbor YAML (`--file`, prípadne `manage_routines.py create FILE`) | Dá sa skontrolovať a opakovane použiť, možno ho spravovať v systéme správy verzií |
| Príznaky (`azd ai routine create --trigger ...`) | Rýchly experiment |

**Názvy polí sa líšia podľa nástroja.** Súbory v [`routines/`](../../../lesson-10-routines/routines) používajú názvy vo formáte camelCase `azd` očakáva (`cronExpression`, `timeZone`, `agentName`). `azd` odmietnuté snake_case v `--file` v našom teste. REST API a Python SDK používajú snake_case (`cron_expression`), takže `manage_routines.py` vykoná prevod za vás.

## 2. Vytvorenie cieľového agenta

Ukážkový agent obsahuje iba pokyny: z niekoľkých poznámok vytvorí trojbodový súhrn standupu. Nastavte koncový bod a potom agenta vytvorte.

```powershell
cd lesson-10-routines
python -m venv .venv; .\.venv\Scripts\Activate.ps1
pip install -r ..\requirements.txt
az login
$env:FOUNDRY_PROJECT_ENDPOINT = "https://<account>.services.ai.azure.com/api/projects/<project>"
$env:FOUNDRY_MODEL = "gpt-5.1"
$env:AGENT_NAME = "standup-digest"
python standup_agent.py create
python standup_agent.py ask
```

```bash
cd lesson-10-routines
python -m venv .venv && source .venv/bin/activate
pip install -r ../requirements.txt
az login
export FOUNDRY_PROJECT_ENDPOINT="https://<account>.services.ai.azure.com/api/projects/<project>"
export FOUNDRY_MODEL="gpt-5.1"
export AGENT_NAME="standup-digest"
python standup_agent.py create
python standup_agent.py ask
```

## 3. Ukážka rutiny bez jej spustenia

`--dry-run` overí súbor (minimálny interval cron, časové pásmo, jeden spúšťač, jedno pole agenta) a vypíše telo požiadavky SDK. Nič sa nevytvorí.

```powershell
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

```bash
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

## 4. Jednorazové spustenie o päť minút

`--run-in-minutes` nahradí dátum v zástupnom texte súboru hodnotou „teraz plus N minút“ v UTC.

```powershell
python manage_routines.py create routines/one-time-digest.yaml --name standup-once --run-in-minutes 5
python manage_routines.py show standup-once
python manage_routines.py runs standup-once
```

```bash
python manage_routines.py create routines/one-time-digest.yaml --name standup-once --run-in-minutes 5
python manage_routines.py show standup-once
python manage_routines.py runs standup-once
```

Hneď po vytvorení `runs` už sa zobrazuje jedno spustenie, `Running` vo fáze `queued`. Skontrolujte ho znova po uplynutí času: zmení sa na `Finished` / `completed`, s `attempt_source` `timer_delivery`, `response_id` a `task_id`. V našom teste sa spustenie skončilo približne sekundu po čase jeho spúšťača.

Rutinu môžete spustiť na požiadanie pomocou `dispatch`; vstup sa použije iba pri tomto spustení:

```powershell
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

```bash
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

## 5. Spustenie podľa plánu a následné pozastavenie

Vytvorte rutinu na pracovné dni, vypíšte ju a potom ju zakážte a znova povoľte. Zakázaná rutina sa nikdy nespustí.

```powershell
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday
python manage_routines.py list
python manage_routines.py disable standup-weekday
python manage_routines.py enable standup-weekday
```

```bash
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday
python manage_routines.py list
python manage_routines.py disable standup-weekday
python manage_routines.py enable standup-weekday
```

Dva `*.disabled.yaml` súbory ukazujú rutiny vytvorené pomocou `enabled: false`: piatkový súhrn a jednu rutinu používajúcu `authorization.identity: creator`. Vytvorte ich zakázané, načítajte ich pomocou `show`, a povoľte ich, iba keď ich chcete spustiť.

## 6. To isté pomocou `azd`

`azd` načíta tie isté súbory. Príkazy vyžadujú koncový bod projektu (`-p`, prípadne `azd ai project set`) a prihlásenú `az` reláciu. Na pomalom počítači môže prvé volanie zlyhať s chybou prihlásenia, kým sa neuloží do vyrovnávacej pamäte token Azure CLI; spustite `az account get-access-token` raz a skúste to znova.

```powershell
azd ai routine create standup-azd --file routines/friday-wrap-up.disabled.yaml
azd ai routine show standup-azd -o json
azd ai routine enable standup-azd
azd ai routine disable standup-azd
azd ai routine run list standup-azd --top 5
azd ai routine dispatch standup-azd --input "Yesterday: demo. Today: retro. Blockers: none."
```

```bash
azd ai routine create standup-azd --file routines/friday-wrap-up.disabled.yaml
azd ai routine show standup-azd -o json
azd ai routine enable standup-azd
azd ai routine disable standup-azd
azd ai routine run list standup-azd --top 5
azd ai routine dispatch standup-azd --input "Yesterday: demo. Today: retro. Blockers: none."
```

Príznaky slúžia na rýchle experimenty, napríklad `azd ai routine create NAME --trigger recurring --cron "0 9 * * 1-5" --time-zone UTC --action agent-response --agent-name standup-digest --enabled=false`. Typ spúšťača, typ akcie a identitu odosielania možno nastaviť iba pri vytváraní; `update` zmení ostatné nastavenia. Úplný zoznam zobrazíte spustením `azd ai routine create --help` .

## Čistenie

Najprv odstráňte **rutiny a až potom agenta**. Zabudnutá rutina bude naďalej spúšťať agenta, ktorý už neexistuje, alebo bude ďalej spotrebúvať tokeny, ak stále existuje. Názvy, pre ktoré sa nič nevytvorilo, jednoducho vrátia správu „nenájdené“.

```powershell
python manage_routines.py delete standup-once
python manage_routines.py delete standup-weekday
azd ai routine delete standup-azd --force --no-prompt
python manage_routines.py list
python standup_agent.py delete
```

```bash
python manage_routines.py delete standup-once
python manage_routines.py delete standup-weekday
azd ai routine delete standup-azd --force --no-prompt
python manage_routines.py list
python standup_agent.py delete
```

`list` pred odstránením agenta by nemalo zobrazovať nič vaše.

## Testovanie offline častí

V koreňovom priečinku úložiska spustite: `python -m unittest discover -v -s tests -p test_routines.py`. Nevyžaduje prístup k Azure.

## Riešenie problémov

| Príznak | Príčina a riešenie |
|---------|---------------|
| `must not run more frequently than once every 5 minutes` | Interval cron kratší ako 5 minút. Použite `*/5` alebo dlhší interval. |
| `routine property "...cron_expression" is not supported; use "cronExpression"` | Príkazu `azd` create ste zadali súbor snake_case . Použite camelCase alebo vytvorte rutinu pomocou `manage_routines.py`. |
| `azd` zlyhá s chybou `AzureDeveloperCLICredential: exit status 1` | Pomalé načítanie `az` tokenu. Spustite `az account get-access-token` raz a potom to skúste znova. |
| `azd ai routine list` zobrazuje správu „Nenašli sa žiadne rutiny“ | Pozorované vo verzii 1.0.0, hoci služba rutiny obsahovala. Použite `python manage_routines.py list`. |
| Jednorazová rutina sa nikdy nespustí | `at` je v minulosti, nemá posun UTC alebo je rutina zakázaná. |
| Chyba 404 pri načítaní `response_id` | spustenia `runs` Pozorované v našom teste; namiesto toho načítajte záznam spustenia z |
| Chyba oprávnení | V projekte potrebujete rolu Foundry User alebo vyššiu. |

## Ďalšie kroky

- Sledujte spustenia rutín, náklady a zlyhania v [Lekcia 12: Monitorovanie v produkcii](../lesson-12-production-monitoring/README.md).
- Porovnajte s volaniami medzi agentmi v [Lekcia 7: A2A](../lesson-7-multi-agent-a2a/README.md).

## Zdroje

- [Spúšťanie agentov pomocou rutín (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines)
- [Nástroj pripomenutí pre hostovaných agentov (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/reminder-tool)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Vyhlásenie o zodpovednosti**:
Tento dokument bol preložený pomocou AI prekladateľskej služby [Co-op Translator](https://github.com/Azure/co-op-translator). Hoci sa snažíme o presnosť, vezmite prosím na vedomie, že automatické preklady môžu obsahovať chyby alebo nepresnosti. Pôvodný dokument v jeho natívnom jazyku by mal byť považovaný za autoritatívny zdroj. Pre kritické informácie sa odporúča profesionálny ľudský preklad. Nie sme zodpovední za žiadne nedorozumenia alebo nesprávne interpretácie vyplývajúce z použitia tohto prekladu.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->