# 10 pamoka: agentų paleidimas pagal tvarkaraštį arba įvykį naudojant procedūras (peržiūra)

> **Peržiūra.** Procedūros ir `azd ai routine` plėtinys yra peržiūros versijos ir gali keistis. Ši pamoka patikrinta pagal Microsoft Learn ir veikiančią paslaugą 2026 m. gruodžio 10 d. (`azure.ai.routines` 1.0.0, `azure-ai-projects` 2.11.0).

Iki šiol kiekvieną agento paleidimą inicijavote patys. A **procedūra** nurodo Microsoft Foundry iškviesti agentą, kai suveikia paleidiklis: nustatytu laiku, pagal cron tvarkaraštį arba gavus įvykį. Šioje pamokoje sukursite nedidelį agentą, kuris parengia „standup“ santrauką, paleisite jį naudodami vienkartinę ir cron procedūrą, peržiūrėsite paleidimus ir viską ištrinsite.

## Kas patikrinta

| Dalis | Būsena |
|------|--------|
| Neprisijungus atliekami testai (`tests/test_routines.py`): YAML schema, minimalus cron intervalas, pagalbinė logika, README komandos, nėra identifikatorių | Vietoje veikia; CI juos paleidžia kiekviename ištraukimo prašyme |
| Agento ir procedūrų kūrimas naudojant Python SDK; vienkartinė procedūra ir `*/5` cron procedūra suveikė ir baigė darbą; `enable`, `disable`, `dispatch`, `list`, `delete` | Veikimas patikrintas 2026 m. gruodžio 10 d. |
| `azd ai routine create --file`, `show`, `delete` | Tiesioginis bandymas. `list` grąžino „No routines found“, nors procedūrų buvo; naudokite SDK `list` (žr. [Trikčių šalinimas](#troubleshooting)) |
| Agento atsakymo nuskaitymas vykdant procedūrą | **Nepatikrinta.** Paleidimo įraše pateikiamas `response_id`, tačiau mūsų bandyme jo užklausa per Responses API grąžino 404 |
| Įvykių paleidikliai (`github_issue`, Teams `custom`) | **Nebandyta.** Jiems reikia GitHub arba Teams ryšio; apie juos rašoma tik pagal Learn dokumentaciją |
| `azd ai routine update`, ir `create` su `--trigger/--at/--time-zone` vėliavomis | **Tiesiogiai nebandyta** |

## Mokymosi tikslai

- Paaiškinti, kas yra procedūra ir kas ja nelaikoma.
- Pasirinkti paleidiklį (vienkartinį, pasikartojantį, įvykio) ir atsižvelgti į jo apribojimus.
- Užrašyti procedūrą YAML faile arba sukurti ją komandinėje eilutėje ar naudojant Python.
- Peržiūrėti paleidimų istoriją, pristabdyti procedūrą ir **ją ištrinti** kad ji nebenaudotų žetonų.

## Būtinosios sąlygos

- 1–2 pamokos (užklausos agentas) ir, jei naudojamas talpinamas variantas, [4 pamoka](../lesson-4-agentdeployment/README.md) ir [5 pamoka](../lesson-5-hosted-agents-production/README.md).
- Microsoft Foundry projektas su `gpt-5.1` dieginiu palaikomame [regione](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines) (ne UK West, Switzerland West, Japan West, UAE North ar Norway East).
- Projekto vaidmuo **Foundry User** arba aukštesnis (lygis) .
- Python 3.12+, Azure CLI (`az login`) ir Azure Developer CLI (`azd`) su procedūrų plėtiniu: `azd ext install azure.ai.routines`.

> **Kaina.** Procedūra veikia nuolat, o kiekvienas jos suveikimas paleidžia modelį, kol ją ištrinate. Ištrinkite visas sukurtas procedūras. Skyrius [Išvalymas](#clean-up) turi būti svarbiausias nuo pat pradžių, o ne paliktas pabaigai.

## 1. Kas yra procedūra

Procedūra yra išsaugota taisyklė: **vienas paleidiklis** ir **vienas veiksmas**. Suveikus paleidikliui, Foundry iškviečia agentą su jūsų išsaugota įvestimi. Procedūra nėra:

| Tai nėra | Kodėl |
|-----------|-----|
| A2A [iškvietimas](../lesson-7-multi-agent-a2a/README.md) A2A atveju vienas agentas iškviečia kitą ir laukia atsakymo. Procedūra neturi iškviečiančiojo: juo vėliau tampa platforma. | CI užduotis arba cron jūsų kompiuteryje |
| Ji vykdoma Foundry aplinkoje, naudojant agento tapatybę, net kai jūsų nešiojamasis kompiuteris išjungtas. | Talpinamo agento vidinis ciklas |
| Talpinamas agentas paleidžia jūsų kodą, kai yra iškviečiamas. Procedūra nusprendžia, | kada *jį iškviesti. Tik talpinamiems agentams skirtas priminimo įrankis leidžia agentui suplanuoti savo paleidimą.* Paleidikliai |

### Paleidiklis

| Suveikimas `type` | Apribojimai | Pagal 5 laukų cron išraišką |
|----------------|-------|--------|
| `schedule` | Tarp paleidimų turi būti bent 5 minutės | paslauga atmeta (privalomas `*/2 * * * *`); `time_zone` IANA arba Windows pavadinimas (Vieną kartą, nurodytu ISO 8601 laiku su UTC poslinkiu) |
| `timer` | Vienkartinis; nesikartoja | Kai problema atidaroma arba uždaroma |
| `github_issue` | Reikia GitHub ryšio, savininko, saugyklos ir | Teams `issue_event` |
| `custom` (Gavus naują kanalo pranešimą) | Reikia Teams ryšio ir kanalo informacijos | Veiksmas, įvestis ir tapatybė |

### Veiksmas yra

- Responses protokolas `invoke_agent_responses_api` (arba) . Tikslą nurodykite pasirinkdami tik vieną iš `invoke_agent_invocations_api`arba `agent_name` . Užklausų ir talpinami agentai veikia; darbo eigos agentai – ne. `agent_endpoint_id`yra tai, ką gauna agentas. Įvykių paleidiklių atveju ją pakeičia įvykio duomenys.
- `input` Pagal numatytuosius nustatymus procedūra vykdoma naudojant
- agento tapatybę **ją vykdo jūsų vardu, tačiau tai galite nustatyti tik kurdami procedūrą.**. `authorization.identity: creator` Nepavykusius iškvietimus bandoma pakartoti
- iki 5 kartų (. Paleidimas pažymimas kaip užbaigtas, kai agento galinis taškas priima iškvietimą ir grąžina 2xx būseną, o ne tada, kai agentas baigia darbą.)YAML failas ar komandinė eilutė?

### Naudokite

| Kada | YAML failą |
|-----|------|
| , arba (`--file`Jį galima peržiūrėti, naudoti pakartotinai ir laikyti šaltinio valdymo sistemoje `manage_routines.py create FILE`) | Vėliavos |
| Greitam bandymui (`azd ai routine create --trigger ...`) | Laukų pavadinimai skiriasi priklausomai nuo įrankio |

**Failuose, esančiuose.** , naudojami camelCase pavadinimai [`routines/`](../../../lesson-10-routines/routines) tikisi `azd` atmetė (`cronExpression`, `timeZone`, `agentName`). `azd` mūsų bandyme. REST API ir Python SDK naudoja snake_case , todėl `--file` konvertuoja už jus. snake_case (`cron_expression`)2. Sukurkite tikslinį agentą `manage_routines.py` Pavyzdinis agentas turi tik instrukcijas: iš kelių užrašų jis parengia trijų punktų „standup“ santrauką. Nustatykite galinį tašką, tada sukurkite agentą.

## 3. Peržiūrėkite procedūrą jos nepaleisdami

patikrina failą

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

## minimalų cron intervalą, laiko juostą, vieną paleidiklį, vieną agento lauką

`--dry-run` ir išveda SDK užklausos turinį. Nieko nesukuriama. (4. Paleiskite vieną kartą po penkių minučių) failo vietos datos reikšmę pakeičia į „dabar plius N minučių“ pagal UTC.

```powershell
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

```bash
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

## Iškart po sukūrimo

`--run-in-minutes` jau rodomas vienas paleidimas,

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

kurio būsena `runs` . Dar kartą patikrinkite praėjus nustatytam laikui: būsena tampa `Running` , su `queued`, `Finished` / `completed`, `attempt_source` `timer_delivery`ir `response_id` . Mūsų bandyme paleidimas baigėsi praėjus maždaug sekundei po numatyto suveikimo laiko. `task_id`Paleiskite procedūrą pagal poreikį naudodami

; įvestis taikoma tik šiam paleidimui: `dispatch`5. Paleiskite pagal tvarkaraštį, tada pristabdykite

```powershell
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

```bash
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

## Sukurkite darbo dienų procedūrą, ją išvardykite, tada išjunkite ir vėl įjunkite. Išjungta procedūra niekada nesuveikia.

Abu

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

failai parodo procedūras, sukurtas naudojant `*.disabled.yaml` : penktadienio apžvalgą ir vieną, kurioje naudojamas `enabled: false`. Sukurkite jas išjungtas, peržiūrėkite naudodami `authorization.identity: creator`, o įjunkite tik tada, kai to reikia. `show`6. Tą patį atlikite su

## nuskaito tuos pačius failus. Komandoms reikia projekto galinio taško `azd`

`azd` , arba (`-p`ir prisijungimo `azd ai project set`) seanso. Lėtesniame kompiuteryje pirmasis iškvietimas gali nepavykti dėl prisijungimo klaidos, kol Azure CLI neišsaugo prieigos rakto podėlyje; vieną kartą paleiskite `az` ir bandykite dar kartą. `az account get-access-token` Vėliavos skirtos greitiems bandymams, pavyzdžiui,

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

. Paleidiklio tipą, veiksmo tipą ir iškvietimo tapatybę galima nustatyti tik kuriant; `azd ai routine create NAME --trigger recurring --cron "0 9 * * 1-5" --time-zone UTC --action agent-response --agent-name standup-digest --enabled=false`keičia likusius parametrus. Visą sąrašą rasite paleidę `update` . `azd ai routine create --help` Išvalymas

## Pirmiausia ištrinkite

procedūras, tada agentą **Palikta procedūra ir toliau bandys iškviesti nebeegzistuojantį agentą arba, jei agentas vis dar veikia, naudos žetonus. Niekada nesukurti pavadinimai tiesiog pateiks pranešimą „not found“.**. prieš ištrindami agentą įsitikinkite, kad nerodoma jokių jūsų procedūrų.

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

`list` Neprisijungus atliekamų dalių testavimas

## Iš saugyklos šakninio katalogo paleiskite:

. Azure prieigos nereikia. `python -m unittest discover -v -s tests -p test_routines.py`Trikčių šalinimas

## Požymis

| Priežastis ir sprendimas | Cron intervalas trumpesnis nei 5 minutės. Naudokite |
|---------|---------------|
| `must not run more frequently than once every 5 minutes` | arba ilgesnį intervalą. `*/5` Komandai |
| `routine property "...cron_expression" is not supported; use "cronExpression"` | create nurodėte `azd` failą. Naudokite camelCase arba sukurkite jį naudodami snake_case nepavyksta; pateikiama `manage_routines.py`. |
| `azd` Lėtas `AzureDeveloperCLICredential: exit status 1` | prieigos rakto gavimas. Vieną kartą paleiskite `az` ir bandykite dar kartą. `az account get-access-token` rodo „No routines found“ |
| `azd ai routine list` 1.0.0 versijoje tai įvyko, nors paslaugoje buvo procedūrų. Naudokite | Vienkartinė procedūra nesuveikia `python manage_routines.py list`. |
| yra praėjęs, nenurodytas UTC poslinkis arba procedūra išjungta. | `at` 404 gaunant paleidimo |
| Mūsų bandyme taip nutiko; paleidimo įrašą nuskaitykite iš `response_id` | vietoj to. `runs` Teisių klaida |
| Projektui reikia Foundry User arba aukštesnio vaidmens. | Tolesni veiksmai |

## Stebėkite procedūrų paleidimus, išlaidas ir klaidas

- 12 pamoka: stebėjimas gamybinėje aplinkoje [Palyginkite su agentų tarpusavio iškvietimais](../lesson-12-production-monitoring/README.md).
- 7 pamoka: A2A [Šaltiniai](../lesson-7-multi-agent-a2a/README.md).

## Agentų paleidimas naudojant procedūras

- [Microsoft Learn (Priminimo įrankis talpinamiems agentams)](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines)
- [Microsoft Learn (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/reminder-tool)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Atsakomybės apribojimas**:
Šis dokumentas buvo išverstas naudojant dirbtinio intelekto vertimo paslaugą [Co-op Translator](https://github.com/Azure/co-op-translator). Nors siekiame tikslumo, prašome atkreipti dėmesį, kad automatiniai vertimai gali turėti klaidų ar netikslumų. Originalus dokumentas jo gimtąja kalba laikomas autoritetingu šaltiniu. Svarbiai informacijai rekomenduojama naudoti profesionalų žmogiškąjį vertimą. Mes neatsakome už jokius nesusipratimus ar neteisingą interpretaciją, kilusią naudojantis šiuo vertimu.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->