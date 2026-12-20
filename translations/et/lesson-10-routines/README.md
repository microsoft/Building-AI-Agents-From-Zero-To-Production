# Õppetund 10: käivita agente ajakava või sündmuse alusel rutiinidega (eelvaade)

> **Eelvaade.** Rutiinid ja `azd ai routine` laiendus on eelvaates ja võivad muutuda. Seda õppetundi kontrolliti Microsoft Learniga ja aktiivse teenusega 10. detsembril 2026 (`azure.ai.routines` 1.0.0, `azure-ai-projects` 2.11.0).

Seni käivitasid iga agendi käituse ise. A **rutiin** annab Microsoft Foundryle korralduse käivitada sinu eest agent, kui päästik käivitub: kindlal ajal, croni ajakava alusel või sündmuse saabumisel. Selles õppetunnis lood väikese „standup’i kokkuvõtte” agendi, käivitad selle ühekordse ja croni rutiiniga, vaatad käitused üle ning kustutad kõik.

## Mida on valideeritud

| Osa | Olek |
|------|--------|
| Võrguühenduseta testid (`tests/test_routines.py`): YAML-i skeem, croni miinimum, abifunktsioonide loogika, README käsud, identifikaatoreid pole | Kohalikult läbitud; CI käivitab need igal tõmbetaotlusel |
| agendi ja rutiinide loomine Pythoni SDK-ga; ühekordne rutiin ja `*/5` croni rutiin käivitusid ja lõpetasid; `enable`, `disable`, `dispatch`, `list`, `delete` | Reaalajas käitus 10. detsembril 2026 |
| `azd ai routine create --file`, `show`, `delete` | Käitus reaalajas. `list` tagastas „No routines found”, kuigi rutiinid olid olemas; kasuta SDK-d `list` (vt [Tõrkeotsing](#troubleshooting)) |
| agendi vastuse lugemine rutiini käituse jaoks | **Pole kontrollitud.** Käituskirje sisaldab `response_id`, kuid meie testis tagastas selle Responses API-st hankimine 404 |
| Sündmusepäästikud (`github_issue`Teams `custom`) | **Ei käivitatud.** Need vajavad GitHubi või Teamsi ühendust; neid kirjeldatakse ainult Learnis |
| `azd ai routine update`, ja `create` koos `--trigger/--at/--time-zone` lippudega | **Ei käivitatud reaalajas** |

## Õpieesmärgid

- Selgita, mis on rutiin ja mis see ei ole.
- Vali päästik (ühekordne, korduv või sündmus) ning arvesta selle piirangutega.
- Kirjuta rutiin YAML-failina või loo see käsurealt või Pythoni abil.
- Loe käituste ajalugu, peata rutiin ja **kustuta see** et see lõpetaks tokenite kulutamise.

## Eeldused

- Õppetunnid 1–2 (viibaagent) ja majutatud juhtumi puhul [Õppetund 4](../lesson-4-agentdeployment/README.md) ja [Õppetund 5](../lesson-5-hosted-agents-production/README.md).
- Microsoft Foundry projekt koos `gpt-5.1` juurutusega, ühes [toetatud piirkonnas](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines) (mitte UK West, Switzerland West, Japan West, UAE North ega Norway East).
- Foundry **kasutaja** roll (või kõrgem) projektis.
- Python 3.12+, Azure CLI (`az login`) ja Azure Developer CLI (`azd`) koos routines-laiendusega: `azd ext install azure.ai.routines`.

> **Maksumus.** Rutiin käivitub korduvalt ja iga käivitus käivitab mudeli, kuni selle kustutad. Kustuta kõik loodud rutiinid. Jaotis [Puhastamine](#clean-up) olgu sul esimesena meeles, mitte viimasena.

## 1. Mis on rutiin

Rutiin on salvestatud reegel: **üks päästik** pluss **üks toiming**. Päästiku käivitumisel kutsub Foundry sinu agenti salvestatud sisendiga. Rutiin ei ole:

| See ei ole | Miks |
|-----------|-----|
| Üks [A2A](../lesson-7-multi-agent-a2a/README.md) kutse | A2A tähendab, et üks agent kutsub teise välja, kuni sina ootad. Rutiinil pole väljakutsujat: hiljem on väljakutsujaks platvorm. |
| CI-töö või cron sinu masinas | See töötab Foundrys agendi identiteediga isegi siis, kui su sülearvuti on välja lülitatud. |
| Majutatud agendi enda tsükkel | Majutatud agent käivitab sinu koodi, kui teda kutsutakse. Rutiin otsustab *millal* teda kutsuda. Ainult majutatud agentidele mõeldud meeldetuletustööriist võimaldab agendil selle asemel ise ajastada. |

### Päästikud

| Päästik `type` | Käivitub | Piirangud |
|----------------|-------|--------|
| `schedule` | 5-väljalise cron-avaldise alusel | Käituste vahele peab jääma vähemalt 5 minutit (teenus lükkab tagasi `*/2 * * * *`); `time_zone` nõutav (IANA või Windowsi nimi) |
| `timer` | Üks kord, ISO 8601 ajana koos UTC nihkega | Ühekordne; ei kordu |
| `github_issue` | Kui probleem avatakse või suletakse | Vajab GitHubi ühendust, omanikku, hoidlat ja `issue_event` |
| `custom` (Teamsi) | Uue kanalisõnumi korral | Vajab Teamsi ühendust ja kanali üksikasju |

### Toiming, sisend ja identiteet

- Toiming on `invoke_agent_responses_api` (Responses-protokoll) või `invoke_agent_invocations_api`. Sihtmärk tuleb nimetada täpselt ühega järgmistest `agent_name` või `agent_endpoint_id`. Viiba- ja majutatud agendid töötavad; töövooagendid mitte.
- `input` on see, mida agent saab. Sündmusepäästikute korral asendab selle sündmuse andmekoormus.
- Vaikimisi käivitatakse rutiin **agendi identiteedina**. `authorization.identity: creator` käivitab selle sinu nimel, kuid saad selle määrata ainult rutiini loomisel.
- Ebaõnnestunud väljakutseid proovitakse uuesti (kuni 5 korda). Käitus märgitakse lõpetatuks, kui agendi lõpp-punkt võtab kutse vastu 2xx-olekukoodiga, mitte siis, kui agent oma töö lõpetab.

### YAML-fail või käsurida?

| Kasuta | Millal |
|-----|------|
| YAML-fail (`--file`, või `manage_routines.py create FILE`) | Ülevaadatav, korratav, lisatav lähtekoodihoidlasse |
| Lipud (`azd ai routine create --trigger ...`) | Kiire katse |

**Väljade nimed erinevad tööriistati.** Failid [`routines/`](../../../lesson-10-routines/routines) kasutavad camelCase-nimesid `azd` eeldab (`cronExpression`, `timeZone`, `agentName`). `azd` tagasi lükatud snake_case versioonis `--file` meie testis. REST API ja Pythoni SDK kasutavad snake_case (`cron_expression`), seega `manage_routines.py` teisendab selle sinu eest.

## 2. Loo sihtagent

Näidisagent sisaldab ainult juhiseid: see muudab mõned märkmed kolmepunktiliseks püstijala koosoleku kokkuvõtteks. Määra lõpp-punkt ja seejärel loo agent.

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

## 3. Vaata rutiini eelvaadet ilma seda saatmata

`--dry-run` valideerib faili (croni miinimumi, ajavööndi, ühe päästiku ja ühe agendivälja) ning prindib SDK päringu sisu. Midagi ei looda.

```powershell
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

```bash
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

## 4. Käivita üks kord viie minuti pärast

`--run-in-minutes` asendab faili kohatäite kuupäeva väärtusega „praegu pluss N minutit” UTC-s.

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

Kohe pärast loomist `runs` kuvatakse juba üks käitus, `Running` olekus `queued`. Kontrolli uuesti pärast aja saabumist: see muutub olekuks `Finished` / `completed`, kus on `attempt_source` `timer_delivery`, üks `response_id` ja üks `task_id`. Meie testis lõppes käitus umbes üks sekund pärast selle päästiku aega.

Käivita rutiin nõudmisel käsuga `dispatch`; sisend kehtib ainult selle käituse kohta:

```powershell
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

```bash
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

## 5. Käivita ajakava alusel ja seejärel peata

Loo tööpäevade rutiin, loetle see ning seejärel keela ja luba uuesti. Keelatud rutiin ei käivitu kunagi.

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

Kaks `*.disabled.yaml` faili näitavad käsuga loodud rutiine `enabled: false`: reede kokkuvõte ning teine, mis kasutab `authorization.identity: creator`. Loo need keelatuna, vaata neid käsuga `show`ja luba ainult siis, kui seda tõesti soovid.

## 6. Sama ka `azd`

`azd` loeb samu faile. Käsud vajavad projekti lõpp-punkti (`-p`, või `azd ai project set`) ja sisselogitud `az` seanssi. Aeglases masinas võib esimene kutse sisselogimisveaga ebaõnnestuda, kuni Azure CLI token on vahemällu salvestatud; käivita `az account get-access-token` üks kord ja proovi uuesti.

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

Lipud on kiireteks katseteks, näiteks `azd ai routine create NAME --trigger recurring --cron "0 9 * * 1-5" --time-zone UTC --action agent-response --agent-name standup-digest --enabled=false`. Päästiku tüübi, toimingu tüübi ja väljakutse identiteedi saab määrata ainult loomisel; `update` muudab ülejäänud seadeid. Käivita `azd ai routine create --help` täieliku loendi kuvamiseks.

## Puhastamine

Kustuta **kõigepealt rutiinid ja seejärel agent**. Alles jäetud rutiin jätkab käivitumist agendil, mida enam pole, või kulutab edasi tokeneid, kui agent on alles. Nimed, mida ei loodudki, annavad lihtsalt teada „not found”.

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

`list` peaks enne agendi kustutamist näitama, et sinu omi pole.

## Testi võrguühenduseta osi

Hoidla juurkaustast: `python -m unittest discover -v -s tests -p test_routines.py`. Azure'i juurdepääsu pole vaja.

## Tõrkeotsing

| Sümptom | Põhjus ja lahendus |
|---------|---------------|
| `must not run more frequently than once every 5 minutes` | Croni intervall alla 5 minuti. Kasuta `*/5` või aeglasemat. |
| `routine property "...cron_expression" is not supported; use "cronExpression"` | Andsid `azd` loomiskäsule snake_case faili. Kasuta camelCase'i või loo see käsuga `manage_routines.py`. |
| `azd` nurjub veaga `AzureDeveloperCLICredential: exit status 1` | Aeglane `az` tokeni hankimine. Käivita `az account get-access-token` üks kord ja proovi uuesti. |
| `azd ai routine list` näitab „No routines found” | Nähtud versioonis 1.0.0, kuigi teenuses olid rutiinid. Kasuta `python manage_routines.py list`. |
| Ühekordne rutiin ei käivitu kunagi | `at` on minevikus, sellel puudub UTC nihe või rutiin on keelatud. |
| 404 käituse hankimisel `response_id` | Nähtud meie testis; loe käituskirjet hoopis `runs` asemel. |
| Õiguste viga | Sul peab projektis olema Foundry Useri või kõrgem roll. |

## Järgmised sammud

- Jälgi rutiinide käitusi, kulusid ja tõrkeid jaotises [Õppetund 12: tootmiskeskkonna seire](../lesson-12-production-monitoring/README.md).
- Võrdle agentidevaheliste kutsetega jaotises [Õppetund 7: A2A](../lesson-7-multi-agent-a2a/README.md).

## Allikad

- [Agentide käivitamine rutiinidega (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines)
- [Meeldetuletustööriist majutatud agentidele (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/reminder-tool)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Lahtiütlus**:
See dokument on tõlgitud kasutades AI tõlketeenust [Co-op Translator](https://github.com/Azure/co-op-translator). Kuigi me püüdleme täpsuse poole, palun pange tähele, et automatiseeritud tõlgetes võib esineda vigu või ebatäpsusi. Originaaldokument selle emakeeles tuleks pidada autoriteetseks allikaks. Olulise teabe puhul soovitatakse kasutada professionaalset inimtõlget. Me ei vastuta selle tõlkega seotud eksimustest või valesti mõistmistest.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->