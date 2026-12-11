# Lekcija 10: izvajanje agentov po urniku ali ob dogodku z rutinami (predogled)

> **Predogled.** Rutine in razširitev `azd ai routine` so v predogledu in se lahko spremenijo. Ta lekcija je bila preverjena glede na Microsoft Learn in delujočo storitev 10. decembra 2026 (`azure.ai.routines` 1.0.0, `azure-ai-projects` 2.11.0).

Doslej ste vsak zagon agenta sprožili sami. A **rutina** pove storitvi Microsoft Foundry, naj ob sprožitvi prožilca za vas pokliče agenta: ob določenem času, po urniku cron ali ob prejemu dogodka. V tej lekciji boste ustvarili majhnega agenta za »povzetek jutranjega sestanka«, ga zagnali z enkratno rutino in rutino cron, pregledali zagone ter vse izbrisali.

## Kaj je bilo preverjeno

| Del | Stanje |
|------|--------|
| Preskusi brez povezave (`tests/test_routines.py`): shema YAML, najmanjši interval cron, pomožna logika, ukazi README, brez identifikatorjev | Lokalni preskusi so uspešni; CI jih zažene ob vsakem zahtevku za združitev |
| Ustvarjanje agenta in rutin s SDK-jem za Python; enkratna rutina in rutina `*/5` cron sta se sprožili in zaključili; `enable`, `disable`, `dispatch`, `list`, `delete` | Zagon v živo 10. decembra 2026 |
| `azd ai routine create --file`, `show`, `delete` | Zagon v živo. `list` je vrnil »Ni najdenih rutin«, čeprav so rutine obstajale; uporabite SDK `list` (glejte [Odpravljanje težav](#troubleshooting)) |
| Branje odgovora agenta za zagon rutine | **Ni preverjeno.** Zapis zagona vsebuje `response_id`, vendar je zahteva za pridobitev prek API-ja Responses v našem preskusu vrnila 404 |
| Prožilci dogodkov (`github_issue`, Teams `custom`) | **Ni bilo izvedeno.** Zahtevajo povezavo GitHub ali Teams; opisani so samo na podlagi Learn |
| `azd ai routine update`, in `create` z `--trigger/--at/--time-zone` zastavicami | **Ni bilo izvedeno v živo** |

## Cilji učenja

- Pojasnite, kaj je rutina in kaj ni.
- Izberite prožilec (enkratni, ponavljajoči se, dogodek) ter upoštevajte njegove omejitve.
- Zapišite rutino kot datoteko YAML ali jo ustvarite v ukazni vrstici oziroma s Pythonom.
- Preberite zgodovino zagonov, začasno zaustavite rutino in jo **izbrišite** ter tako preprečite porabo žetonov.

## Predpogoji

- Lekciji 1–2 (agent s pozivom) in za gostovano uporabo še [Lekcija 4](../lesson-4-agentdeployment/README.md) ter [Lekcija 5](../lesson-5-hosted-agents-production/README.md).
- Projekt Microsoft Foundry z uvedbo `gpt-5.1` v [podprti regiji](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines) (ne v UK West, Switzerland West, Japan West, UAE North ali Norway East).
- Vloga **Foundry User** ali višja (ali višje) v projektu.
- Python 3.12+, Azure CLI (`az login`) in Azure Developer CLI (`azd`) z razširitvijo routines: `azd ext install azure.ai.routines`.

> **Stroški.** Rutina se sproža znova in znova, ob vsakem sproženju pa se zažene model, dokler je ne izbrišete. Izbrišite vsako ustvarjeno rutino. Razdelek [Čiščenje](#clean-up) imejte v mislih že na začetku, ne šele na koncu.

## 1. Kaj je rutina

Rutina je shranjeno pravilo: **en prožilec** in **eno dejanje**. Ko se prožilec sproži, Foundry pokliče vašega agenta z vhodnimi podatki, ki ste jih shranili. Rutina ni:

| To ni | Zakaj |
|-----------|-----|
| Klic [A2A](../lesson-7-multi-agent-a2a/README.md) klic | Pri A2A en agent med čakanjem pokliče drugega. Rutina nima klicatelja: klicatelj je platforma, in to pozneje. |
| Opravilo CI ali cron v vašem računalniku | Izvaja se v Foundryju z identiteto agenta, tudi ko je vaš prenosnik izklopljen. |
| Lastna zanka gostovanega agenta | Gostovani agent izvede vašo kodo, ko je poklican. Rutina določa, *kdaj* naj ga pokliče. Orodje za opomnike, ki je na voljo samo gostovanim agentom, omogoča agentu, da sam načrtuje klice. |

### Prožilci

| Prožilec `type` | Sproži se | Omejitve |
|----------------|-------|--------|
| `schedule` | Po izrazu cron s 5 polji | Med zagoni mora miniti vsaj 5 minut (storitev zavrne `*/2 * * * *`); `time_zone` zahtevano (ime IANA ali Windows) |
| `timer` | Enkrat, ob času ISO 8601 z odmikom UTC | Izvede se samo enkrat; ne ponavlja se |
| `github_issue` | Ko je težava odprta ali zaprta | Zahteva povezavo GitHub, lastnika, repozitorij in `issue_event` |
| `custom` (Teams) | Ob novem sporočilu v kanalu | Zahteva povezavo Teams in podrobnosti kanala |

### Dejanje, vhod in identiteta

- Dejanje je `invoke_agent_responses_api` (protokol Responses) ali `invoke_agent_invocations_api`. Cilj poimenujte natanko z enim od naslednjih polj: `agent_name` ali `agent_endpoint_id`. Agenti s pozivom in gostovani agenti delujejo; agenti poteka dela ne.
- `input` je tisto, kar prejme agent. Pri prožilcih dogodkov ga nadomesti koristni tovor dogodka.
- Privzeto se rutina izvaja kot **identiteta agenta**. `authorization.identity: creator` jo izvede kot vi, vendar to lahko nastavite samo ob ustvarjanju rutine.
- Neuspele dispečerske klice sistem poskusi znova (do 5-krat). Zagon je označen kot dokončan, ko končna točka agenta sprejme klic s stanjem 2xx, ne pa ko agent konča svoje delo.

### Datoteka YAML ali ukazna vrstica?

| Uporabite | Kdaj |
|-----|------|
| Datoteka YAML (`--file`ali `manage_routines.py create FILE`) | jo je mogoče pregledati in ponoviti ter jo shraniti v nadzor različic |
| Zastavice (`azd ai routine create --trigger ...`) | hiter preizkus |

**Imena polj se razlikujejo glede na orodje.** Datoteke v [`routines/`](../../../lesson-10-routines/routines) uporabljajo imena v camelCase `azd` pričakuje (`cronExpression`, `timeZone`, `agentName`). `azd` zavrnjeno snake_case v `--file` v našem preskusu. API REST in SDK za Python uporabljata snake_case (`cron_expression`), zato `manage_routines.py` pretvori imena namesto vas.

## 2. Ustvarite ciljnega agenta

Primer agenta vsebuje samo navodila: nekaj zapiskov pretvori v povzetek jutranjega sestanka s tremi alinejami. Nastavite končno točko in ga nato ustvarite.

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

## 3. Predogled rutine brez pošiljanja

`--dry-run` preveri datoteko (najmanjši interval cron, časovni pas, en prožilec, eno polje agenta) in izpiše telo SDK-ja. Nič se ne ustvari.

```powershell
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

```bash
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

## 4. Enkratni zagon čez pet minut

`--run-in-minutes` nadomesti nadomestni datum v datoteki z vrednostjo »zdaj plus N minut« v UTC.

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

Takoj po ustvarjanju `runs` že prikaže en zagon `Running` v fazi `queued`. Po izteku časa ga znova zaženite: postane `Finished` / `completed`, z `attempt_source` `timer_delivery`, `response_id` in `task_id`. V našem preskusu se je zagon končal približno eno sekundo po sprožitvi.

Ročno sprožite rutino z `dispatch`; vhod velja samo za ta zagon:

```powershell
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

```bash
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

## 5. Zaženite po urniku in nato začasno zaustavite

Ustvarite rutino za delovne dni, jo prikažite ter nato onemogočite in znova omogočite. Onemogočena rutina se nikoli ne sproži.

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

Dve `*.disabled.yaml` datoteki prikazujeta rutini, ustvarjeni z `enabled: false`: petkov povzetek in drugo, ki uporablja `authorization.identity: creator`. Ustvarite ju kot onemogočeni, preberite z `show`in omogočite samo, ko to res želite.

## 6. Enako z `azd`

`azd` prebere iste datoteke. Ukazi zahtevajo končno točko projekta (`-p`, ali `azd ai project set`) in prijavljeno `az` sejo. V počasnem računalniku lahko prvi klic spodleti z napako pri prijavi, dokler se žeton Azure CLI ne shrani v predpomnilnik; enkrat zaženite `az account get-access-token` in poskusite znova.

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

Zastavice so namenjene hitrim preizkusom, na primer `azd ai routine create NAME --trigger recurring --cron "0 9 * * 1-5" --time-zone UTC --action agent-response --agent-name standup-digest --enabled=false`. Vrsto prožilca, vrsto dejanja in identiteto za dispečiranje je mogoče nastaviti samo ob ustvarjanju; `update` spremeni preostalo. Za celoten seznam zaženite `azd ai routine create --help` .

## Čiščenje

Najprej izbrišite **rutine, nato agenta**. Rutina, ki ostane, še naprej sproža klice do neobstoječega agenta ali pa še naprej porablja žetone, če agent obstaja. Za imena, ki niso bila nikoli ustvarjena, se preprosto prikaže »ni najdeno«.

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

`list` preden izbrišete agenta, preverite, ali ne prikazuje ničesar vašega.

## Preskusite dele brez povezave

V korenski mapi repozitorija zaženite: `python -m unittest discover -v -s tests -p test_routines.py`. Dostop do Azure ni potreben.

## Odpravljanje težav

| Simptom | Vzrok in rešitev |
|---------|---------------|
| `must not run more frequently than once every 5 minutes` | Interval cron je krajši od 5 minut. Uporabite `*/5` ali daljši interval. |
| `routine property "...cron_expression" is not supported; use "cronExpression"` | Ukazu `azd` za ustvarjanje ste podali snake_case datoteko. Uporabite camelCase ali jo ustvarite z `manage_routines.py`. |
| `azd` se konča z napako `AzureDeveloperCLICredential: exit status 1` | Počasno pridobivanje `az` žetona. Enkrat zaženite `az account get-access-token` in poskusite znova. |
| `azd ai routine list` prikaže »Ni najdenih rutin« | To se je zgodilo v različici 1.0.0, ko je storitev vseeno imela rutine. Uporabite `python manage_routines.py list`. |
| Enkratna rutina se nikoli ne sproži | `at` je v preteklosti, nima odmika UTC ali pa je rutina onemogočena. |
| Napaka 404 pri pridobivanju `response_id` | zagona se je pojavila v našem preskusu; zapis zagona preberite iz `runs` namesto tega. |
| Napaka dovoljenj | V projektu potrebujete vlogo Foundry User ali višjo. |

## Naslednji koraki

- Spremljajte zagone rutin, stroške in napake v [Lekcija 12: spremljanje produkcije](../lesson-12-production-monitoring/README.md).
- Primerjajte s klici med agenti v [Lekcija 7: A2A](../lesson-7-multi-agent-a2a/README.md).

## Viri

- [Izvajanje agentov z rutinami (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines)
- [Orodje za opomnike za gostovane agente (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/reminder-tool)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Omejitev odgovornosti**:
Ta dokument je bil preveden z uporabo AI prevajalske storitve [Co-op Translator](https://github.com/Azure/co-op-translator). Čeprav si prizadevamo za natančnost, vas prosimo, da upoštevate, da avtomatizirani prevodi lahko vsebujejo napake ali netočnosti. Izvirni dokument v njegovem izvirnem jeziku je treba obravnavati kot avtoritativni vir. Za kritične informacije je priporočljiv strokovni človeški prevod. Ne odgovarjamo za morebitna nesporazume ali napačne interpretacije, ki izhajajo iz uporabe tega prevoda.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->