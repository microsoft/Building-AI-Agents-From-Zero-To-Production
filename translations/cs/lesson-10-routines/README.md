# Lekce 10: Spouštění agentů podle plánu nebo události pomocí rutin (náhled)

> **Náhled.** Rutiny a rozšíření `azd ai routine` jsou ve fázi náhledu a mohou se změnit. Tato lekce byla ověřena podle Microsoft Learn a živé služby dne 10. prosince 2026 (`azure.ai.routines` 1.0.0, `azure-ai-projects` 2.11.0).

Dosud jste každé spuštění agenta zahajovali sami. **Rutina** říká Microsoft Foundry, aby za vás při aktivaci spouštěče zavolalo agenta: v určený čas, podle plánu cron nebo při přijetí události. V této lekci vytvoříte jednoduchého agenta „standup digest“, spustíte ho pomocí jednorázové rutiny a rutiny cron, prohlédnete si spuštění a vše odstraníte.

## Co bylo ověřeno

| Část | Stav |
|------|--------|
| Offline testy (`tests/test_routines.py`): schéma YAML, minimální interval cron, pomocná logika, příkazy README, žádné identifikátory | Lokálně prošly; CI je spouští při každém požadavku na začlenění |
| Vytvoření agenta a rutin pomocí Python SDK; jednorázová rutina a `*/5` rutina cron se každá spustila a dokončila; `enable`, `disable`, `dispatch`, `list`, `delete` | Živě spuštěno 10. prosince 2026 |
| `azd ai routine create --file`, `show`, `delete` | Živé spuštění. `list` vrátilo „Nebyly nalezeny žádné rutiny“, přestože rutiny existovaly; použijte SDK `list` (viz [Řešení potíží](#troubleshooting)) |
| Čtení odpovědi agenta pro spuštění rutiny | **Neověřeno.** Záznam spuštění obsahuje `response_id`, ale při pokusu o načtení z rozhraní Responses API se v našem testu vrátila chyba 404 |
| Spouštěče událostí (`github_issue`Teams `custom`) | **Nespouštěno.** Vyžadují připojení ke GitHubu nebo Teams; jsou popsány pouze podle Learn |
| `azd ai routine update`, a `create` s `--trigger/--at/--time-zone` příznaky | **Živě nespouštěno** |

## Cíle výuky

- Vysvětlete, co je rutina a co není.
- Vyberte spouštěč (jednorázový, opakovaný, událost) a dodržujte jeho omezení.
- Napište rutinu jako soubor YAML nebo ji vytvořte z příkazového řádku či pomocí Pythonu.
- Prohlédněte si historii spuštění, pozastavte rutinu a **odstraňte ji** aby přestala spotřebovávat tokeny.

## Požadavky

- Lekce 1–2 (agent s promptem) a pro hostované prostředí [Lekce 4](../lesson-4-agentdeployment/README.md) a [Lekce 5](../lesson-5-hosted-agents-production/README.md).
- Projekt Microsoft Foundry s `gpt-5.1` nasazením v [podporované oblasti](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines) (nikoli UK West, Switzerland West, Japan West, UAE North nebo Norway East).
- Rolí **Foundry User** nebo vyšší (nebo vyšší) v projektu.
- Python 3.12+, Azure CLI (`az login`) a Azure Developer CLI (`azd`) s rozšířením routines: `azd ext install azure.ai.routines`.

> **Náklady.** Rutina se bude spouštět opakovaně a při každém spuštění se spustí model, dokud ji neodstraníte. Odstraňte všechny vytvořené rutiny. Na část [Úklid](#clean-up) myslete hned, ne až nakonec.

## 1. Co je rutina

Rutina je uložené pravidlo: **jeden spouštěč** plus **jedna akce**. Když se spouštěč aktivuje, Foundry zavolá vašeho agenta se vstupem, který jste uložili. Rutina není:

| Není to | Proč |
|-----------|-----|
| volání [A2A](../lesson-7-multi-agent-a2a/README.md) volání | A2A je situace, kdy jeden agent volá druhého a vy čekáte. Rutina nemá žádného volajícího: později jím bude platforma. |
| Úloha CI nebo cron na vašem počítači | Spouští se ve Foundry pod identitou agenta, i když je váš notebook vypnutý. |
| Vlastní smyčka hostovaného agenta | Hostovaný agent spouští váš kód při zavolání. Rutina rozhoduje, *kdy* ho zavolat. Nástroj připomenutí dostupný pouze hostovaným agentům umožňuje agentovi naplánovat si spuštění samostatně. |

### Spouštěče

| Spouštěč `type` | Aktivuje se | Omezení |
|----------------|-------|--------|
| `schedule` | Podle pětisložkového výrazu cron | Mezi spuštěními musí být alespoň 5 minut (služba odmítne `*/2 * * * *`); `time_zone` povinný (název IANA nebo Windows) |
| `timer` | Jednou, v čase ISO 8601 s posunem UTC | Jednorázové; neopakuje se |
| `github_issue` | Při otevření nebo zavření problému | Vyžaduje připojení ke GitHubu, vlastníka, úložiště a `issue_event` |
| `custom` (Teams) | Při nové zprávě v kanálu | Vyžaduje připojení k Teams a podrobnosti o kanálu |

### Akce, vstup a identita

- Akce je `invoke_agent_responses_api` (protokol Responses) nebo `invoke_agent_invocations_api`. Cíl pojmenujte přesně jedním z těchto údajů: `agent_name` nebo `agent_endpoint_id`. Fungují agenti s prompty a hostovaní agenti; agenti workflow nefungují.
- `input` je to, co agent obdrží. U spouštěčů událostí ho nahrazuje datová část události.
- Ve výchozím nastavení se rutina spouští pod **identitou agenta**. `authorization.identity: creator` spustí ji jako vy, ale tuto možnost lze nastavit pouze při vytváření rutiny.
- Neúspěšná odeslání se opakují (až 5krát). Spuštění je označeno jako dokončené, když koncový bod agenta přijme volání se stavem 2xx, nikoli až když agent dokončí svou práci.

### Soubor YAML, nebo příkazový řádek?

| Použijte | Kdy |
|-----|------|
| Soubor YAML (`--file`, nebo `manage_routines.py create FILE`) | Lze zkontrolovat a opakovat, lze uložit do správy zdrojového kódu |
| Příznaky (`azd ai routine create --trigger ...`) | Rychlý experiment |

**Názvy polí se v jednotlivých nástrojích liší.** Soubory v [`routines/`](../../../lesson-10-routines/routines) používají názvy ve formátu camelCase `azd` očekává (`cronExpression`, `timeZone`, `agentName`). `azd` odmítnuto snake_case v `--file` v našem testu. REST API a Python SDK používají snake_case (`cron_expression`), takže `manage_routines.py` převod provede za vás.

## 2. Vytvoření cílového agenta

Ukázkový agent obsahuje pouze instrukce: z několika poznámek sestaví tříbodový souhrn standupu. Nastavte koncový bod a poté agenta vytvořte.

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

## 3. Náhled rutiny bez jejího spuštění

`--dry-run` ověří soubor (minimální interval cron, časové pásmo, jeden spouštěč, jedno pole agenta) a vypíše tělo požadavku SDK. Nic se nevytvoří.

```powershell
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

```bash
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

## 4. Jednorázové spuštění za pět minut

`--run-in-minutes` nahradí zástupné datum v souboru hodnotou „nyní plus N minut“ v UTC.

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

Ihned po vytvoření `runs` už zobrazuje jedno spuštění, `Running` ve fázi `queued`. Po uplynutí času ji spusťte znovu: změní se na `Finished` / `completed`, s `attempt_source` `timer_delivery`, `response_id` a `task_id`. V našem testu spuštění skončilo přibližně jednu sekundu po čase jeho aktivace.

Spuštění rutiny na vyžádání pomocí `dispatch`; vstup se použije pouze pro toto spuštění:

```powershell
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

```bash
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

## 5. Spuštění podle plánu a následné pozastavení

Vytvořte rutinu pro všední dny, vypište ji a poté ji zakažte a znovu povolte. Zakázaná rutina se nikdy nespustí.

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

Tyto dva `*.disabled.yaml` soubory zobrazují rutiny vytvořené pomocí `enabled: false`: páteční shrnutí a další rutinu používající `authorization.identity: creator`. Vytvořte je zakázané, načtěte je pomocí `show`a povolte pouze tehdy, když to opravdu chcete.

## 6. Totéž pomocí `azd`

`azd` načte stejné soubory. Příkazy vyžadují koncový bod projektu (`-p`, případně `azd ai project set`) a přihlášenou `az` relaci. Na pomalém počítači může první volání selhat s chybou přihlášení, dokud se neuloží token Azure CLI do mezipaměti; spusťte `az account get-access-token` jednou a zkuste to znovu.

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

Příznaky slouží k rychlým experimentům, například `azd ai routine create NAME --trigger recurring --cron "0 9 * * 1-5" --time-zone UTC --action agent-response --agent-name standup-digest --enabled=false`. Typ spouštěče, typ akce a identitu odeslání lze nastavit pouze při vytvoření; `update` změní zbytek. Úplný seznam zobrazíte spuštěním `azd ai routine create --help` .

## Úklid

Nejprve odstraňte **rutiny a potom agenta**. Zbývající rutina bude dál volat agenta, který už neexistuje, případně bude dál spotřebovávat tokeny, pokud existuje. U názvů, které se nikdy nevytvořily, se jednoduše zobrazí zpráva „nenalezeno“.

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

`list` před odstraněním agenta by neměl zobrazovat žádné vaše položky.

## Testování offline částí

Z kořenového adresáře úložiště spusťte: `python -m unittest discover -v -s tests -p test_routines.py`. Nevyžaduje přístup k Azure.

## Řešení potíží

| Příznak | Příčina a řešení |
|---------|---------------|
| `must not run more frequently than once every 5 minutes` | Interval cron kratší než 5 minut. Použijte `*/5` nebo delší interval. |
| `routine property "...cron_expression" is not supported; use "cronExpression"` | Předali jste příkazu `azd` create soubor snake_case . Použijte camelCase nebo soubor vytvořte pomocí `manage_routines.py`. |
| `azd` selže s chybou `AzureDeveloperCLICredential: exit status 1` | Načtení tokenu `az` je pomalé. Spusťte `az account get-access-token` jednou a potom to zkuste znovu. |
| `azd ai routine list` zobrazuje zprávu „Nebyly nalezeny žádné rutiny“ | Pozorováno ve verzi 1.0.0, přestože služba rutiny měla. Použijte `python manage_routines.py list`. |
| Jednorázová rutina se nikdy nespustí | `at` je v minulosti, nemá posun UTC nebo je rutina zakázaná. |
| Chyba 404 při načítání `response_id` | spuštění. V našem testu jsme zaznamenali; záznam spuštění načtěte z `runs` místo toho. |
| Chyba oprávnění | V projektu potřebujete roli Foundry User nebo vyšší. |

## Další kroky

- Sledujte spuštění rutin, náklady a chyby v [Lekce 12: monitorování v produkci](../lesson-12-production-monitoring/README.md).
- Porovnejte s voláními mezi agenty v [Lekce 7: A2A](../lesson-7-multi-agent-a2a/README.md).

## Zdroje

- [Spouštění agentů pomocí rutin (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines)
- [Nástroj připomenutí pro hostované agenty (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/reminder-tool)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Prohlášení o omezení odpovědnosti**:
Tento dokument byl přeložen pomocí AI překladatelské služby [Co-op Translator](https://github.com/Azure/co-op-translator). Přestože usilujeme o co největší přesnost, mějte prosím na paměti, že automatizované překlady mohou obsahovat chyby nebo nepřesnosti. Originální dokument v jeho mateřském jazyce by měl být považován za autoritativní zdroj. Pro kritické informace se doporučuje profesionální lidský překlad. Nejsme odpovědní za jakékoli nedorozumění nebo nesprávné interpretace vzniklé použitím tohoto překladu.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->