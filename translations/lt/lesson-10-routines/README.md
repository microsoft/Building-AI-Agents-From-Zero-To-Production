# 10 pamoka: agentų vykdymas pagal tvarkaraštį arba įvykį naudojant rutinas (peržiūra)

> **Peržiūra.** Rutinos ir `azd ai routine` plėtinys yra peržiūros stadijoje ir gali keistis. Ši pamoka patikrinta pagal Microsoft Learn ir veikiančią paslaugą 2026 m. gruodžio 10 d. (`azure.ai.routines` 1.0.0, `azure-ai-projects` 2.11.0).

Iki šiol kiekvieną agento vykdymą paleidote patys. A **rutina** nurodo Microsoft Foundry iškviesti agentą už jus, kai suveikia paleidiklis: nustatytu laiku, pagal cron tvarkaraštį arba gavus įvykį. Šioje pamokoje sukursite mažą „standup“ suvestinės agentą, paleisite jį naudodami vienkartinę ir cron rutiną, peržiūrėsite vykdymus ir viską ištrinsite.

## Kas patikrinta

| Dalis | Būsena |
|------|--------|
| Atsijungus vykdomi testai (`tests/test_routines.py`): YAML schema, mažiausias cron intervalas, pagalbinė logika, README komandos, nėra identifikatorių | Vietoje veikia; CI juos vykdo kiekviename pull request |
| Agento ir rutinų kūrimas naudojant Python SDK; suveikė ir buvo užbaigta vienkartinė rutina bei `*/5` cron rutina; `enable`, `disable`, `dispatch`, `list`, `delete` | Tiesiogiai patikrinta 2026 m. gruodžio 10 d. |
| `azd ai routine create --file`, `show`, `delete` | Tiesioginis vykdymas. `list` grąžino „No routines found“, nors rutinos egzistavo; naudokite SDK `list` (žr. [Trikčių šalinimas](#troubleshooting)) |
| Agento atsakymo nuskaitymas vykdant rutiną | **Nepatikrinta.** Vykdymo įraše pateikiamas `response_id`, bet mūsų bandyme užklausa per Responses API grąžino 404 |
| Įvykių paleidikliai (`github_issue`, Teams `custom`) | **Nepaleista.** Jiems reikia GitHub arba Teams ryšio; apie juos rašoma tik remiantis Learn |
| `azd ai routine update`, ir `create` su `--trigger/--at/--time-zone` vėliavomis | **Tiesiogiai nepaleista** |

## Mokymosi tikslai

- Paaiškinti, kas yra rutina ir kas ji nėra.
- Pasirinkti paleidiklį (vienkartinį, pasikartojantį, įvykio) ir atsižvelgti į jo apribojimus.
- Parašyti rutinos YAML failą arba sukurti ją komandinėje eilutėje ar naudojant Python.
- Peržiūrėti vykdymų istoriją, pristabdyti rutiną ir **ją ištrinti** kad ji nustotų naudoti žetonus.

## Būtinosios sąlygos

- 1–2 pamokos (raginimo agentas) o priglobtam atvejui – [4 pamoka](../lesson-4-agentdeployment/README.md) ir [5 pamoka](../lesson-5-hosted-agents-production/README.md).
- Microsoft Foundry projektas su `gpt-5.1` dieginiu, esantis [palaikomame regione](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines) (ne UK West, Switzerland West, Japan West, UAE North ar Norway East).
- Projekte jums priskirtas vaidmuo **Foundry User** arba aukštesnis (arba aukštesnis) .
- Python 3.12+, Azure CLI (`az login`) ir Azure Developer CLI (`azd`) su routines plėtiniu: `azd ext install azure.ai.routines`.

> **Kaina.** Rutina veikia toliau, o kiekvieną kartą suveikus vykdomas modelis, kol ją ištrinsite. Ištrinkite visas sukurtas rutinas. Skyrių [Išvalymas](#clean-up) reikia įsidėmėti nuo pat pradžių, o ne palikti pabaigai.

## 1. Kas yra rutina

Rutina yra išsaugota taisyklė: **vienas paleidiklis** ir **vienas veiksmas**. Suveikus paleidikliui, Foundry iškviečia jūsų agentą su išsaugota įvestimi. Rutina nėra:

| Tai nėra | Kodėl |
|-----------|-----|
| A2A [A2A](../lesson-7-multi-agent-a2a/README.md) iškvietimas | A2A atveju vienas agentas iškviečia kitą, kol jūs laukiate. Rutina neturi iškvietėjo: juo vėliau tampa platforma. |
| CI užduotis arba cron jūsų kompiuteryje | Ji vykdoma Foundry aplinkoje, naudojant agento tapatybę, net kai jūsų nešiojamasis kompiuteris išjungtas. |
| Pačios priglobto agento ciklas | Priglobtas agentas vykdo jūsų kodą, kai yra iškviečiamas. Rutina nusprendžia, *kada* jį iškviesti. Tik priglobtiems agentams skirtas priminimo įrankis leidžia agentui pačiam suplanuoti vykdymą. |

### Paleidikliai

| Paleidiklis `type` | Suveikimo atvejis | Apribojimai |
|----------------|-------|--------|
| `schedule` | Pagal 5 laukų cron išraišką | Tarp vykdymų turi būti bent 5 minutės (paslauga atmeta `*/2 * * * *`); `time_zone` reikalingas (IANA arba Windows laiko juostos pavadinimas) |
| `timer` | Vieną kartą, ISO 8601 laiku su UTC poslinkiu | Vienkartinis; nekartojamas |
| `github_issue` | Kai problema atidaroma arba uždaroma | Reikia GitHub ryšio, savininko, saugyklos ir `issue_event` |
| `custom` (Teams) | Gavus naują kanalo pranešimą | Reikia Teams ryšio ir kanalo informacijos |

### Veiksmas, įvestis ir tapatybė

- Veiksmas yra `invoke_agent_responses_api` (Responses protokolas) arba `invoke_agent_invocations_api`. Paskirties vietą nurodykite tiksliai vienu iš šių laukų: `agent_name` arba `agent_endpoint_id`. Veikia raginimo ir priglobti agentai; darbo eigos agentai – ne.
- `input` yra tai, ką gauna agentas. Įvykių paleidiklių atveju ją pakeičia įvykio duomenys.
- Pagal numatytuosius nustatymus rutina vykdoma naudojant **agento tapatybę**. `authorization.identity: creator` vykdo ją kaip jūs, tačiau šią parinktį galite nustatyti tik kurdami rutiną.
- Nesėkmingi išsiuntimai bandomi pakartotinai (iki 5 kartų). Vykdymas pažymimas kaip užbaigtas, kai agento galinis punktas priima iškvietimą su 2xx būsena, o ne tada, kai agentas baigia savo darbą.

### YAML failas ar komandinė eilutė?

| Naudokite | Kada naudoti |
|-----|------|
| YAML failas (`--file`arba `manage_routines.py create FILE`) | Galima peržiūrėti ir kartoti, įtraukti į versijų valdymą |
| Vėliavos (`azd ai routine create --trigger ...`) | Greitas bandymas |

**Laukų pavadinimai skiriasi pagal įrankį.** Failuose, esančiuose [`routines/`](../../../lesson-10-routines/routines) naudojami camelCase pavadinimai `azd` tikisi (`cronExpression`, `timeZone`, `agentName`). `azd` atmesta snake_case su `--file` mūsų bandyme. REST API ir Python SDK naudoja snake_case (`cron_expression`), todėl `manage_routines.py` konvertuoja už jus.

## 2. Sukurkite tikslinį agentą

Pavyzdinis agentas turi tik instrukcijas: jis paverčia kelias pastabas trijų punktų „standup“ suvestine. Nustatykite galinį punktą ir sukurkite agentą.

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

## 3. Peržiūrėkite rutiną jos nepaleisdami

`--dry-run` patikrina failą (cron minimumą, laiko juostą, vieną paleidiklį, vieną agento lauką) ir išveda SDK užklausos turinį. Nieko nesukuriama.

```powershell
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

```bash
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

## 4. Paleiskite vieną kartą, po penkių minučių

`--run-in-minutes` failo vietos datos reikšmę pakeičia į „dabar plius N minučių“ UTC laiku.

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

Iškart po sukūrimo `runs` jau rodomas vienas vykdymas, `Running` kurio būsena `queued`. Patikrinkite dar kartą, kai ateis nustatytas laikas: būsena taps `Finished` / `completed`, su `attempt_source` `timer_delivery`, `response_id` ir `task_id`. Mūsų bandyme vykdymas baigėsi praėjus maždaug sekundei po paleidimo laiko.

Paleiskite rutiną pareikalavus naudodami `dispatch`; įvestis taikoma tik šiam vykdymui:

```powershell
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

```bash
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

## 5. Vykdykite pagal tvarkaraštį, tada pristabdykite

Sukurkite darbo dienų rutiną, ją išvardykite, tada išjunkite ir vėl įjunkite. Išjungta rutina niekada nesuveikia.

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

Du `*.disabled.yaml` failai rodo rutinas, sukurtas naudojant `enabled: false`: penktadienio apžvalgą ir vieną rutiną, naudojančią `authorization.identity: creator`. Sukurkite jas išjungtas, peržiūrėkite naudodami `show`, o įjunkite tik tada, kai to reikia.

## 6. Tas pats naudojant `azd`

`azd` nuskaito tuos pačius failus. Komandoms reikia projekto galinio punkto (`-p`, arba `azd ai project set`) ir prisijungimo `az` seanso. Lėtame kompiuteryje pirmasis iškvietimas gali nepavykti dėl prisijungimo klaidos, kol nebus išsaugotas Azure CLI žetonas; vieną kartą paleiskite `az account get-access-token` ir bandykite dar kartą.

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

Vėliavos skirtos greitiems bandymams, pavyzdžiui, `azd ai routine create NAME --trigger recurring --cron "0 9 * * 1-5" --time-zone UTC --action agent-response --agent-name standup-digest --enabled=false`. Paleidiklio tipą, veiksmo tipą ir išsiuntimo tapatybę galima nustatyti tik kuriant rutiną; `update` pakeičia likusius parametrus. Paleiskite `azd ai routine create --help` kad pamatytumėte visą sąrašą.

## Išvalymas

Pirmiausia ištrinkite **rutinas, o tada agentą**. Palikta rutina ir toliau bandys iškviesti nebeegzistuojantį agentą arba naudos žetonus, jei agentas vis dar veikia. Niekada nesukurtų objektų pavadinimai tiesiog pateikia pranešimą „not found“.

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

`list` prieš ištrindami agentą turėtų rodyti, kad jums nepriklausančių objektų nėra.

## Neprisijungus vykdomų dalių testavimas

Iš saugyklos šakninio katalogo: `python -m unittest discover -v -s tests -p test_routines.py`. Azure prieigos nereikia.

## Trikčių šalinimas

| Požymis | Priežastis ir sprendimas |
|---------|---------------|
| `must not run more frequently than once every 5 minutes` | Cron intervalas trumpesnis nei 5 minutės. Naudokite `*/5` arba ilgesnį intervalą. |
| `routine property "...cron_expression" is not supported; use "cronExpression"` | Komandai `azd` sukurti pateikėte snake_case failą. Naudokite camelCase arba sukurkite jį naudodami `manage_routines.py`. |
| `azd` nepavyksta, rodoma `AzureDeveloperCLICredential: exit status 1` | Lėtas `az` žetono gavimas. Paleiskite `az account get-access-token` vieną kartą, tada bandykite dar kartą. |
| `azd ai routine list` rodoma „No routines found“ | Tai pastebėta 1.0.0 versijoje, nors paslaugoje buvo rutinų. Naudokite `python manage_routines.py list`. |
| Vienkartinė rutina niekada nesuveikia | `at` laikas yra praėjęs, nenurodytas UTC poslinkis arba rutina išjungta. |
| 404 gaunant vykdymo `response_id` | Mūsų bandyme tai pastebėta; vietoj to nuskaitykite vykdymo įrašą iš `runs` . |
| Leidimo klaida | Projekte jums reikia Foundry User arba aukštesnio vaidmens. |

## Tolesni veiksmai

- Rutinos vykdymus, išlaidas ir klaidas stebėkite skiltyje [12 pamoka: stebėsena produkcinėje aplinkoje](../lesson-12-production-monitoring/README.md).
- Palyginkite su agentų tarpusavio iškvietimais [7 pamoka: A2A](../lesson-7-multi-agent-a2a/README.md).

## Šaltiniai

- [Agentų vykdymas naudojant rutinas (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines)
- [Priminimo įrankis priglobtiems agentams (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/reminder-tool)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Atsakomybės apribojimas**:
Šis dokumentas buvo išverstas naudojant dirbtinio intelekto vertimo paslaugą [Co-op Translator](https://github.com/Azure/co-op-translator). Nors siekiame tikslumo, prašome atkreipti dėmesį, kad automatiniai vertimai gali turėti klaidų ar netikslumų. Originalus dokumentas jo gimtąja kalba laikomas autoritetingu šaltiniu. Svarbiai informacijai rekomenduojama naudoti profesionalų žmogiškąjį vertimą. Mes neatsakome už jokius nesusipratimus ar neteisingą interpretaciją, kilusią naudojantis šiuo vertimu.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->