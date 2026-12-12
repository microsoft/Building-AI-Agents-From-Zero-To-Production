# Õppetund 10: käivita agente ajakava või sündmuse alusel rutiinidega (eelvaade)

> **Eelvaade.** Rutiinid ja `azd ai routine` laiendus on eelvaates ning võivad muutuda. Seda õppetundi kontrolliti Microsoft Learnis ja reaalteenuses 10. detsembril 2026 (`azure.ai.routines` 1.0.0, `azure-ai-projects` 2.11.0).

Seni käivitasid iga agendi käivituse ise. A **rutiin** annab Microsoft Foundryle korralduse käivitada agent sinu eest, kui käivitustingimus täitub: kindlal ajal, croni ajakava alusel või sündmuse saabumisel. Selles õppetunnis lood väikese „standup’i kokkuvõtte“ agendi, käivitad selle ühekordse ja cron-rutiiniga, vaatad käivitusi ning kustutad kõik loodud ressursid.

## Kontrollitud toimingud

| Osa | Olek |
|------|--------|
| Ühenduseta testid (`tests/test_routines.py`): YAML-i skeem, croni miinimumintervall, abiloogika, README käsud, identifikaatorid puuduvad | Läbitud lokaalselt; CI käivitab testid iga tõmbetaotluse korral |
| Agendi ja rutiinide loomine Pythoni SDK-ga; nii ühekordne rutiin kui ka `*/5` cron-rutiin käivitusid ja lõpetasid; `enable`, `disable`, `dispatch`, `list`, `delete` | Reaalajas käivitamine 10. detsembril 2026 |
| `azd ai routine create --file`, `show`, `delete` | Reaalajas käivitamine. `list` tagastas „Rutiine ei leitud“, kuigi rutiinid olid olemas; kasuta SDK-d `list` (vaata [Tõrkeotsing](#troubleshooting)) |
| Agendi vastuse lugemine rutiini käivituse kohta | **Kontrollimata.** Käivituse kirje sisaldab `response_id`, kuid meie testis tagastas selle toomine Responses API-st 404 |
| Sündmusepäästikud (`github_issue`, Teams `custom`) | **Ei käivitatud.** Need vajavad GitHubi või Teamsi ühendust; neid kirjeldatakse ainult Learnis |
| `azd ai routine update`, ja `create` koos `--trigger/--at/--time-zone` lippudega | **Reaalajas ei käivitatud** |

## Õpieesmärgid

- Selgita, mis on rutiin ja mis see ei ole.
- Vali päästik (ühekordne, korduv, sündmus) ning arvesta selle piirangutega.
- Kirjuta rutiin YAML-failina või loo see käsurealt või Pythoni abil.
- Vaata käivituste ajalugu, peata rutiin ja **kustuta see** nii et see lõpetaks tokenite kulutamise.

## Eeltingimused

- Õppetunnid 1–2 (viibaga agent) ning majutatud variandi jaoks [Õppetund 4](../lesson-4-agentdeployment/README.md) ja [Õppetund 5](../lesson-5-hosted-agents-production/README.md).
- Microsoft Foundry projekt koos `gpt-5.1` juurutusega piirkonnas, mida [toetatakse](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines) (mitte UK West, Switzerland West, Japan West, UAE North ega Norway East).
- Projektis on vaja **Foundry Useri** rolli (või kõrgemat rolli) .
- Python 3.12+, Azure CLI (`az login`) ja Azure Developer CLI (`azd`) koos rutiinide laiendiga: `azd ext install azure.ai.routines`.

> **Kulu.** Rutiin käivitub korduvalt ja iga käivitus kasutab mudelit, kuni rutiini kustutad. Kustuta kõik loodud rutiinid. Jaotis [Puhastamine](#clean-up) peaks sul kõigepealt meeles olema, mitte viimasena.

## 1. Mis on rutiin

Rutiin on salvestatud reegel: **üks päästik** pluss **üks toiming**. Päästiku täitumisel kutsub Foundry sinu agenti salvestatud sisendiga. Rutiin ei ole järgmine:

| See ei ole | Miks |
|-----------|-----|
| A2A [A2A](../lesson-7-multi-agent-a2a/README.md) kutse | A2A puhul kutsub üks agent teist välja, kuni sina ootad. Rutiinil pole helistajat: selleks on platvorm, hiljem. |
| CI-töö või cron sinu arvutis | See käivitub Foundrys agendi identiteediga isegi siis, kui su sülearvuti on välja lülitatud. |
| Majutatud agendi enda tsükkel | Majutatud agent käivitab sinu koodi, kui teda kutsutakse. Rutiin otsustab, *millal* teda kutsuda. Ainult majutatud agentidele mõeldud meeldetuletustööriist võimaldab agendil endal käivituse ajastada. |

### Päästikud

| Päästik `type` | Käivitub | Piirangud |
|----------------|-------|--------|
| `schedule` | 5-väljalise cron-avaldiste alusel | Käivituste vahe peab olema vähemalt 5 minutit (teenus lükkab tagasi `*/2 * * * *`); `time_zone` nõutav (IANA või Windowsi ajavööndinimi) |
| `timer` | Üks kord, ISO 8601 ajana koos UTC nihkega | Ühekordne; ei kordu |
| `github_issue` | Probleemi avamisel või sulgemisel | Vajab GitHubi ühendust, omanikku, hoidlat ja `issue_event` |
| `custom` (Teamsi) | uue kanaliteate korral | Vajab Teamsi ühendust ja kanali üksikasju |

### Toiming, sisend ja identiteet

- Toiming on `invoke_agent_responses_api` (Responses-protokoll) või `invoke_agent_invocations_api`. Määra sihtmärk täpselt ühega järgmistest: `agent_name` või `agent_endpoint_id`. Viiba- ja majutatud agendid töötavad; töövooagendid mitte.
- `input` on see, mille agent saab. Sündmusepäästikute puhul asendab sündmuse sisu selle.
- Vaikimisi käivitub rutiin **agendi identiteediga**. `authorization.identity: creator` käivitab selle sinu identiteediga, kuid saad seda määrata ainult rutiini loomisel.
- Ebaõnnestunud edastusi proovitakse uuesti (kuni 5 korda). Käivitus märgitakse lõpetatuks, kui agendi lõpp-punkt võtab kutse vastu 2xx olekukoodiga, mitte siis, kui agent on oma töö lõpetanud.

### YAML-fail või käsurida?

| Kasuta | Millal |
|-----|------|
| YAML-faili (`--file`või `manage_routines.py create FILE`) | ülevaadatav, korratav, lisatav lähtekoodihoidlasse |
| Lipud (`azd ai routine create --trigger ...`) | kiire katse |

**Väljade nimed erinevad tööriistati.** Failid asukohas [`routines/`](../../../lesson-10-routines/routines) kasutavad camelCase-nimesid, mida `azd` ootab (`cronExpression`, `timeZone`, `agentName`). `azd` lükati tagasi snake_case vormis `--file` meie testis. REST API ja Pythoni SDK kasutavad snake_case (`cron_expression`), seega `manage_routines.py` teisendab need sinu eest.

## 2. Loo sihtagent

Näidisagent sisaldab ainult juhiseid: see muudab mõned märkmed kolme punktiga standup’i kokkuvõtteks. Määra lõpp-punkt ja loo seejärel agent.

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

## 3. Rutiini eelvaade ilma seda käivitamata

`--dry-run` valideerib faili (croni miinimumintervalli, ajavööndi, ühe päästiku ja ühe agendivälja) ning prindib SDK päringu sisu. Midagi ei looda.

```powershell
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

```bash
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

## 4. Käivita üks kord, viie minuti pärast

`--run-in-minutes` asendab faili kohatäitja kuupäeva UTC-s väärtusega „praegu pluss N minutit“.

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

Kohe pärast loomist `runs` kuvab juba ühe käivituse, `Running` olekus `queued`. Vaata uuesti pärast aja saabumist: see muutub olekuks `Finished` / `completed`, millel on `attempt_source` `timer_delivery`, üks `response_id` ja üks `task_id`. Meie testis lõppes käivitus umbes sekund pärast päästiku aega.

Käivita rutiin nõudmisel käsuga `dispatch`; sisend kehtib ainult selle käivituse puhul:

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

Kaks `*.disabled.yaml` faili näitavad käsuga loodud rutiine `enabled: false`: reede kokkuvõte ja üks, mis kasutab `authorization.identity: creator`. Loo need keelatuna, loe neid käsuga `show`ja luba ainult siis, kui seda tõesti soovid.

## 6. Sama käsuga `azd`

`azd` loeb samu faile. Käskude jaoks on vaja projekti lõpp-punkti (`-p`või `azd ai project set`) ning sisselogitud `az` seanssi. Aeglases arvutis võib esimene kutse sisselogimistõrkega ebaõnnestuda, kuni Azure CLI token vahemällu salvestatakse; käivita `az account get-access-token` üks kord ja proovi uuesti.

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

Lipud sobivad kiireteks katseteks, näiteks `azd ai routine create NAME --trigger recurring --cron "0 9 * * 1-5" --time-zone UTC --action agent-response --agent-name standup-digest --enabled=false`. Päästiku tüübi, toimingu tüübi ja edastuse identiteedi saab määrata ainult loomisel; `update` muudab ülejäänud seadeid. Käivita `azd ai routine create --help` kogu loendi vaatamiseks.

## Puhastamine

Kustuta **kõigepealt rutiinid ja seejärel agent**. Alles jäetud rutiin käivitub pidevalt agendi puhul, mida enam pole, või kulutab selle olemasolul endiselt tokeneid. Nimed, mille all midagi ei loodud, annavad lihtsalt teate „ei leitud“.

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

`list` ei tohiks enne agendi kustutamist enam midagi sinu oma näidata.

## Ühenduseta osade testimine

Hoidla juurkataloogis käivita: `python -m unittest discover -v -s tests -p test_routines.py`. Azure’i juurdepääsu pole vaja.

## Tõrkeotsing

| Sümptom | Põhjus ja lahendus |
|---------|---------------|
| `must not run more frequently than once every 5 minutes` | Cron-intervall alla 5 minuti. Kasuta vähemalt `*/5` või pikemat intervalli. |
| `routine property "...cron_expression" is not supported; use "cronExpression"` | Andsid käsule `azd` loomiseks snake_case faili. Kasuta camelCase’i või loo see käsuga `manage_routines.py`. |
| `azd` ebaõnnestub veaga `AzureDeveloperCLICredential: exit status 1` | Aeglane `az` tokeni hankimine. Käivita `az account get-access-token` üks kord ja proovi siis uuesti. |
| `azd ai routine list` annab teate „Rutiine ei leitud“ | Nähtud versioonis 1.0.0, kuigi teenuses olid rutiinid olemas. Kasuta käsku `python manage_routines.py list`. |
| Ühekordne rutiin ei käivitu kunagi | `at` on minevikus, sellel puudub UTC nihe või rutiin on keelatud. |
| 404 käivituse `response_id` | toomisel. Meie testis loe käivituse kirjet hoopis käsuga `runs` . |
| Õiguste viga | Projektis on vaja Foundry Useri rolli või kõrgemat. |

## Järgmised sammud

- Jälgi rutiinide käivitusi, kulusid ja tõrkeid [Õppetund 12: tootmiskeskkonna seire](../lesson-12-production-monitoring/README.md).
- Võrdle agentidevaheliste kutsetega [Õppetund 7: A2A](../lesson-7-multi-agent-a2a/README.md).

## Allikad

- [Käivita agente rutiinidega (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines)
- [Meeldetuletustööriist majutatud agentidele (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/reminder-tool)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Lahtiütlus**:
See dokument on tõlgitud kasutades AI tõlketeenust [Co-op Translator](https://github.com/Azure/co-op-translator). Kuigi me püüdleme täpsuse poole, palun pange tähele, et automatiseeritud tõlgetes võib esineda vigu või ebatäpsusi. Originaaldokument selle emakeeles tuleks pidada autoriteetseks allikaks. Olulise teabe puhul soovitatakse kasutada professionaalset inimtõlget. Me ei vastuta selle tõlkega seotud eksimustest või valesti mõistmistest.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->