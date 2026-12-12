# Lekce 10: Spouštění agentů podle plánu nebo události pomocí rutin (náhled)

> **Náhled.** Rutiny a rozšíření `azd ai routine` jsou v předběžném vydání a mohou se změnit. Tato lekce byla ověřena podle Microsoft Learn a živé služby dne 10. prosince 2026 (`azure.ai.routines` 1.0.0, `azure-ai-projects` 2.11.0).

Dosud jste každé spuštění agenta zahajovali sami. A **rutina** říká Microsoft Foundry, aby za vás vyvolal agenta, když se aktivuje spouštěč: v určený čas, podle plánu cron nebo při příchodu události. V této lekci vytvoříte jednoduchého agenta pro „souhrn standupu“, spustíte ho pomocí jednorázové rutiny a rutiny cron, prohlédnete si spuštění a vše odstraníte.

## Co bylo ověřeno

| Část | Stav |
|------|--------|
| Offline testy (`tests/test_routines.py`): schéma YAML, minimální interval cron, pomocná logika, příkazy README, žádné identifikátory | Lokálně úspěšné; CI je spouští při každém požadavku na začlenění |
| Vytvoření agenta a rutin pomocí Python SDK; jednorázová rutina a rutina `*/5` cron se každá aktivovala a dokončila; `enable`, `disable`, `dispatch`, `list`, `delete` | Živě spuštěno 10. prosince 2026 |
| `azd ai routine create --file`, `show`, `delete` | Živě spuštěno. `list` vrátilo „Nebyly nalezeny žádné rutiny“, přestože rutiny existovaly; použijte SDK `list` (viz [Řešení potíží](#troubleshooting)) |
| Čtení odpovědi agenta pro spuštění rutiny | **Neověřeno.** Záznam spuštění poskytuje `response_id`, ale při našem testu jeho načtení z Responses API vrátilo chybu 404 |
| Spouštěče událostí (`github_issue`, Teams `custom`) | **Nespouštěno.** Vyžadují připojení ke GitHubu nebo Teams; jsou popsány pouze podle Learn |
| `azd ai routine update`, a `create` s `--trigger/--at/--time-zone` příznaky | **Živě nespouštěno** |

## Cíle výuky

- Vysvětlit, co je rutina a co není.
- Zvolit spouštěč (jednorázový, opakovaný, událost) a respektovat jeho omezení.
- Zapsat rutinu jako soubor YAML nebo ji vytvořit z příkazového řádku či pomocí Pythonu.
- Prohlížet historii spuštění, pozastavit rutinu a **odstranit ji** aby přestala spotřebovávat tokeny.

## Předpoklady

- Lekce 1–2 (agenta s promptem) a pro hostovaný případ [Lekce 4](../lesson-4-agentdeployment/README.md) a [Lekce 5](../lesson-5-hosted-agents-production/README.md).
- Projekt Microsoft Foundry s `gpt-5.1` nasazením v [podporované oblasti](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines) (nikoli UK West, Switzerland West, Japan West, UAE North ani Norway East).
- rolí **Foundry User** nebo vyšší (nebo vyšší) v projektu.
- Python 3.12+, Azure CLI (`az login`) a Azure Developer CLI (`azd`) s rozšířením routines: `azd ext install azure.ai.routines`.

> **Náklady.** Rutina se bude opakovaně aktivovat a při každé aktivaci se spustí model, dokud ji neodstraníte. Odstraňte každou vytvořenou rutinu. Část [Úklid](#clean-up) si připomeňte hned, ne až na konci.

## 1. Co je rutina

Rutina je uložené pravidlo: **jeden spouštěč** a **jedna akce**. Když se spouštěč aktivuje, Foundry zavolá vašeho agenta se zadaným vstupem. Rutina není:

| Není to | Proč |
|-----------|-----|
| volání [A2A](../lesson-7-multi-agent-a2a/README.md) volání | A2A je situace, kdy jeden agent zavolá druhého, zatímco čekáte. Rutina nemá volajícího: volajícím je později platforma. |
| úloha CI nebo cron na vašem počítači | Běží ve Foundry pod identitou agenta, i když je váš notebook vypnutý. |
| vlastní smyčka hostovaného agenta | Hostovaný agent spouští váš kód, když je zavolán. Rutina určuje, *kdy* ho zavolat. Nástroj připomenutí dostupný pouze hostovaným agentům naopak umožňuje agentovi naplánovat si vlastní spuštění. |

### Spouštěče

| Spouštěč `type` | Aktivuje se | Omezení |
|----------------|-------|--------|
| `schedule` | Podle pětisložkového výrazu cron | Mezi spuštěními musí být alespoň 5 minut (služba odmítá `*/2 * * * *`); `time_zone` povinné (název IANA nebo Windows) |
| `timer` | Jednou, v čase ISO 8601 s posunem UTC | Jednorázové; neopakuje se |
| `github_issue` | Při otevření nebo zavření issue | Vyžaduje připojení ke GitHubu, vlastníka, úložiště a `issue_event` |
| `custom` (Teams) | Při nové zprávě v kanálu | Vyžaduje připojení k Teams a podrobnosti o kanálu |

### Akce, vstup a identita

- Akce používá `invoke_agent_responses_api` (protokol Responses) nebo `invoke_agent_invocations_api`. Cíl pojmenujte přesně jedním z těchto polí: `agent_name` nebo `agent_endpoint_id`. Agenti s promptem i hostovaní agenti fungují; agenti workflow nikoli.
- `input` je to, co agent obdrží. U spouštěčů událostí jej nahrazuje datová část události.
- Ve výchozím nastavení se rutina spouští jako **identita agenta**. `authorization.identity: creator` spouští ji jako vy, ale toto nastavení lze určit pouze při vytváření rutiny.
- Neúspěšná odeslání se opakují (až 5 pokusů). Spuštění je označeno jako dokončené, když koncový bod agenta přijme volání se stavem 2xx, nikoli až když agent dokončí svou práci.

### Soubor YAML, nebo příkazový řádek?

| Použijte | Kdy |
|-----|------|
| Soubor YAML (`--file`, nebo `manage_routines.py create FILE`) | Lze kontrolovat a opakovat, lze uložit do správy zdrojového kódu |
| Příznaky (`azd ai routine create --trigger ...`) | Rychlý experiment |

**Názvy polí se liší podle nástroje.** Soubory v [`routines/`](../../../lesson-10-routines/routines) používají názvy camelCase `azd` očekává (`cronExpression`, `timeZone`, `agentName`). `azd` odmítnuto snake_case ve formátu `--file` v našem testu. REST API a Python SDK používají snake_case (`cron_expression`), takže `manage_routines.py` převádí za vás.

## 2. Vytvoření cílového agenta

Ukázkový agent obsahuje pouze pokyny: z několika poznámek vytvoří tříbodový souhrn standupu. Nastavte koncový bod a potom agenta vytvořte.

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

## 3. Náhled rutiny bez jejího odeslání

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

Ihned po vytvoření už `runs` zobrazuje jedno spuštění, `Running` ve fázi `queued`. Po uplynutí času jej znovu zkontrolujte: změní se na `Finished` / `completed`, s `attempt_source` `timer_delivery`, `response_id` a `task_id`. V našem testu spuštění skončilo přibližně sekundu po čase aktivace.

Aktivujte rutinu na požádání pomocí `dispatch`; vstup platí pouze pro toto spuštění:

```powershell
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

```bash
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

## 5. Spuštění podle plánu a následné pozastavení

Vytvořte rutinu pro všední dny, vypište ji a pak ji zakažte a znovu povolte. Zakázaná rutina se nikdy neaktivuje.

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

Dva `*.disabled.yaml` soubory ukazují rutiny vytvořené pomocí `enabled: false`: pátečního shrnutí a jedné rutiny používající `authorization.identity: creator`. Vytvořte je zakázané, přečtěte je pomocí `show`a povolte je pouze tehdy, když to opravdu chcete.

## 6. Totéž pomocí `azd`

`azd` čte stejné soubory. Příkazy vyžadují koncový bod projektu (`-p`, nebo `azd ai project set`) a přihlášenou `az` relaci. Na pomalém počítači může první volání selhat kvůli chybě přihlášení, dokud se neuloží token Azure CLI do mezipaměti; spusťte `az account get-access-token` jednou a opakujte pokus.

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

Příznaky slouží k rychlým experimentům, například `azd ai routine create NAME --trigger recurring --cron "0 9 * * 1-5" --time-zone UTC --action agent-response --agent-name standup-digest --enabled=false`. Typ spouštěče, typ akce a identitu odesílatele lze nastavit pouze při vytváření; `update` mění zbývající nastavení. Úplný seznam zobrazíte pomocí `azd ai routine create --help` .

## Úklid

Nejprve odstraňte **rutiny a potom agenta**. Zbývající rutina bude dál volat neexistujícího agenta, případně bude dál spotřebovávat tokeny, pokud agent existuje. U názvů, které se nikdy nevytvořily, se jednoduše zobrazí „nenalezeno“.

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

`list` před odstraněním agenta by nemělo zobrazovat žádné vaše položky.

## Testování offline částí

V kořenové složce úložiště spusťte: `python -m unittest discover -v -s tests -p test_routines.py`. Nevyžaduje přístup k Azure.

## Řešení potíží

| Příznak | Příčina a řešení |
|---------|---------------|
| `must not run more frequently than once every 5 minutes` | Interval cron kratší než 5 minut. Použijte `*/5` nebo delší interval. |
| `routine property "...cron_expression" is not supported; use "cronExpression"` | V příkazu `azd` create jste zadali snake_case soubor. Použijte camelCase nebo jej vytvořte pomocí `manage_routines.py`. |
| `azd` selže s chybou `AzureDeveloperCLICredential: exit status 1` | Pomalé `az` načítání tokenu. Spusťte `az account get-access-token` jednou a pak pokus opakujte. |
| `azd ai routine list` hlásí „Nebyly nalezeny žádné rutiny“ | Zaznamenáno ve verzi 1.0.0, přestože služba rutiny obsahovala. Použijte `python manage_routines.py list`. |
| Jednorázová rutina se nikdy neaktivuje | `at` je v minulosti, nemá posun UTC nebo je rutina zakázaná. |
| Chyba 404 při načítání spuštění `response_id` | Zaznamenáno v našem testu; záznam spuštění čtěte z `runs` místo toho. |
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