# Lecția 10: Rulează agenți după un program sau la un eveniment cu rutine (previzualizare)

> **Previzualizare.** Rutinele și extensia `azd ai routine` sunt în previzualizare și se pot modifica. Această lecție a fost verificată în raport cu Microsoft Learn și serviciul activ la 10 decembrie 2026 (`azure.ai.routines` 1.0.0, `azure-ai-projects` 2.11.0).

Până acum, ai pornit personal fiecare rulare a unui agent. O **rutină** îi spune Microsoft Foundry să invoce un agent pentru tine atunci când se declanșează un declanșator: la o anumită oră, după un program cron sau la sosirea unui eveniment. În această lecție creezi un agent simplu de tip „rezumat al ședinței zilnice”, îl rulezi cu o rutină cu declanșare unică și una cron, inspectezi rulările și ștergi totul.

## Ce a fost verificat

| Parte | Stare |
|------|--------|
| Teste offline (`tests/test_routines.py`): schema YAML, intervalul minim cron, logica funcțiilor auxiliare, comenzile README, fără identificatori | Trec local; CI le rulează la fiecare solicitare de integrare |
| Crearea agentului și a rutinelor cu SDK-ul Python; o rutină cu declanșare unică și o rutină `*/5` cron s-au declanșat și s-au încheiat fiecare; `enable`, `disable`, `dispatch`, `list`, `delete` | Rulare activă la 10 decembrie 2026 |
| `azd ai routine create --file`, `show`, `delete` | Rulare activă. `list` a returnat „Nu s-au găsit rutine” deși existau rutine; folosește SDK-ul `list` (consultă [Depanare](#troubleshooting)) |
| Citirea răspunsului agentului pentru o rulare de rutină | **Neverificat.** Înregistrarea rulării furnizează un `response_id`, dar preluarea acestuia din Responses API a returnat eroarea 404 în testul nostru |
| Declanșatoare de evenimente (`github_issue`, Teams `custom`) | **Nerulat.** Au nevoie de o conexiune GitHub sau Teams; sunt descrise doar pe baza Learn |
| `azd ai routine update`, și `create` cu `--trigger/--at/--time-zone` opțiuni | **Nerulat în mediul activ** |

## Obiective de învățare

- Explică ce este o rutină și ce nu este.
- Alege un declanșator (cu declanșare unică, recurent, de eveniment) și respectă-i limitele.
- Scrie o rutină într-un fișier YAML sau creeaz-o din linia de comandă ori cu Python.
- Consultă istoricul rulărilor, întrerupe o rutină și **șterge-o** ca să nu mai consume tokenuri.

## Cerințe preliminare

- Lecțiile 1–2 (un agent cu prompt) și, pentru cazul găzduit, [Lecția 4](../lesson-4-agentdeployment/README.md) și [Lecția 5](../lesson-5-hosted-agents-production/README.md).
- Un proiect Microsoft Foundry cu o `gpt-5.1` implementare, într-o [regiune acceptată](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines) (nu UK West, Switzerland West, Japan West, UAE North sau Norway East).
- Rolul **Foundry User** sau unul superior (sau superior) în proiect.
- Python 3.12+, Azure CLI (`az login`) și Azure Developer CLI (`azd`) cu extensia routines: `azd ext install azure.ai.routines`.

> **Cost.** O rutină continuă să se declanșeze, iar fiecare declanșare rulează modelul, până când o ștergi. Șterge fiecare rutină pe care o creezi. Secțiunea [Curățare](#clean-up) trebuie să-ți vină în minte prima, nu ultima.

## 1. Ce este o rutină

O rutină este o regulă stocată: **un declanșator** plus **o acțiune**. Când se declanșează, Foundry apelează agentul cu intrarea pe care ai stocat-o. O rutină nu este:

| Nu este | De ce |
|-----------|-----|
| Un apel [A2A](../lesson-7-multi-agent-a2a/README.md) de tip | A2A este un agent care apelează alt agent în timp ce aștepți. O rutină nu are un apelant: platforma este apelantul, mai târziu. |
| O sarcină CI sau un cron de pe calculatorul tău | Rulează în Foundry, cu identitatea agentului, chiar și când laptopul tău este oprit. |
| Bucla proprie a agentului găzduit | Un agent găzduit îți rulează codul când este apelat. O rutină decide *când* să-l apeleze. Instrumentul de mementouri disponibil doar pentru agenții găzduiți permite unui agent să-și programeze singur apelurile. |

### Declanșatoare

| Declanșator `type` | Se declanșează | Limite |
|----------------|-------|--------|
| `schedule` | La o expresie cron cu 5 câmpuri | Cel puțin 5 minute între rulări (serviciul respinge `*/2 * * * *`); `time_zone` necesară (nume IANA sau Windows) |
| `timer` | O dată, la o oră ISO 8601 cu decalaj UTC | O singură declanșare; nu se repetă |
| `github_issue` | Când se deschide sau se închide o problemă | Necesită o conexiune GitHub, un proprietar, un depozit și `issue_event` |
| `custom` (Teams) | La un mesaj nou într-un canal | Necesită o conexiune Teams și detaliile canalului |

### Acțiune, intrare și identitate

- Acțiunea este `invoke_agent_responses_api` (protocolul Responses) sau `invoke_agent_invocations_api`. Specifică ținta folosind exact unul dintre `agent_name` sau `agent_endpoint_id`. Agenții cu prompt și cei găzduiți funcționează; agenții de flux de lucru nu.
- `input` este ceea ce primește agentul. Pentru declanșatoarele de evenimente, payloadul evenimentului o înlocuiește.
- În mod implicit, rutina rulează cu **identitatea agentului**. `authorization.identity: creator` o rulează ca tine, dar o poți seta doar când creezi rutina.
- Expedierile eșuate sunt reîncercate (de până la 5 ori). O rulare este marcată ca finalizată când punctul final al agentului acceptă apelul cu un cod de stare 2xx, nu când agentul își termină activitatea.

### Fișier YAML sau linie de comandă?

| Folosește | Când |
|-----|------|
| Un fișier YAML (`--file`, sau `manage_routines.py create FILE`) | Ușor de revizuit, repetabil, poate fi inclus în controlul versiunilor |
| Opțiuni (`azd ai routine create --trigger ...`) | Un experiment rapid |

**Numele câmpurilor diferă în funcție de instrument.** Fișierele din [`routines/`](../../../lesson-10-routines/routines) folosesc denumirile camelCase `azd` așteaptă (`cronExpression`, `timeZone`, `agentName`). `azd` respins snake_case în `--file` în testul nostru. REST API și SDK-ul Python folosesc snake_case (`cron_expression`), așa că `manage_routines.py` convertește pentru tine.

## 2. Creează agentul țintă

Agentul exemplu conține doar instrucțiuni: transformă câteva notițe într-un rezumat al ședinței zilnice, în trei puncte. Setează punctul final, apoi creează agentul.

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

## 3. Previzualizează o rutină fără s-o trimiți

`--dry-run` validează fișierul (intervalul minim cron, fusul orar, un singur declanșator, un singur câmp pentru agent) și afișează corpul SDK-ului. Nu se creează nimic.

```powershell
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

```bash
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

## 4. Rulează o dată, peste cinci minute

`--run-in-minutes` înlocuiește data substituentă din fișier cu „acum plus N minute”, în UTC.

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

Imediat după creare, `runs` afișează deja o rulare, `Running` în faza `queued`. Ruleaz-o din nou după ce trece ora: devine `Finished` / `completed`, cu `attempt_source` `timer_delivery`, un `response_id` și un `task_id`. În testul nostru, rularea s-a încheiat la aproximativ o secundă după ora declanșării.

Declanșează o rutină la cerere cu `dispatch`; intrarea se aplică numai acestei rulări:

```powershell
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

```bash
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

## 5. Rulează după un program, apoi întrerupe rutina

Creează rutina pentru zilele lucrătoare, listeaz-o, apoi dezactiveaz-o și reactiveaz-o. O rutină dezactivată nu se declanșează niciodată.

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

Cele două `*.disabled.yaml` fișiere arată rutine create cu `enabled: false`: un rezumat de vineri și unul care folosește `authorization.identity: creator`. Creează-le dezactivate, citește-le cu `show`, apoi activează-le doar când intenționezi să o faci.

## 6. Același lucru cu `azd`

`azd` citește aceleași fișiere. Comenzile au nevoie de un punct final de proiect (`-p`, sau de `azd ai project set`) și de o sesiune autentificată `az` . Pe un calculator lent, primul apel poate eșua cu o eroare de autentificare până când tokenul Azure CLI este pus în cache; rulează `az account get-access-token` o dată și încearcă din nou.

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

Opțiunile sunt utile pentru experimente rapide, de exemplu `azd ai routine create NAME --trigger recurring --cron "0 9 * * 1-5" --time-zone UTC --action agent-response --agent-name standup-digest --enabled=false`. Tipul declanșatorului, tipul acțiunii și identitatea de expediere pot fi setate doar la creare; `update` modifică restul. Rulează `azd ai routine create --help` pentru lista completă.

## Curățare

Șterge mai întâi **rutinele, apoi agentul**. O rutină rămasă continuă să se declanșeze pentru un agent care nu mai există sau continuă să consume tokenuri dacă acesta există. Numele pentru care nu s-a creat nimic indică pur și simplu „nu a fost găsit”.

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

`list` ar trebui să nu mai afișeze nimic de-al tău înainte să ștergi agentul.

## Testează componentele offline

Din rădăcina depozitului: `python -m unittest discover -v -s tests -p test_routines.py`. Nu are nevoie de acces la Azure.

## Depanare

| Simptom | Cauză și remediu |
|---------|---------------|
| `must not run more frequently than once every 5 minutes` | Intervalul cron este sub 5 minute. Folosește `*/5` sau un interval mai lung. |
| `routine property "...cron_expression" is not supported; use "cronExpression"` | Ai dat comenzii `azd` de creare un snake_case fișier. Folosește camelCase sau creează-l cu `manage_routines.py`. |
| `azd` eșuează cu `AzureDeveloperCLICredential: exit status 1` | Preluarea tokenului este lentă. Rulează `az` o dată, apoi încearcă din nou. `az account get-access-token` spune „Nu s-au găsit rutine” |
| `azd ai routine list` Observat în versiunea 1.0.0, deși serviciul avea rutine. Folosește | O rutină cu declanșare unică nu se declanșează niciodată `python manage_routines.py list`. |
| este în trecut, nu are un decalaj UTC sau rutina este dezactivată. | `at` Eroare 404 la preluarea |
| unei rulări `response_id` | Observat în testul nostru; citește înregistrarea rulării din `runs` în schimb. |
| Eroare de permisiune | Ai nevoie de rolul Foundry User sau unul superior în proiect. |

## Pașii următori

- Urmărește rulările, costurile și eșecurile rutinelor în [Lecția 12: monitorizarea în producție](../lesson-12-production-monitoring/README.md).
- Compară cu apelurile agent-la-agent în [Lecția 7: A2A](../lesson-7-multi-agent-a2a/README.md).

## Surse

- [Rulează agenți cu rutine (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines)
- [Instrumentul de mementouri pentru agenții găzduiți (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/reminder-tool)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Declinare a responsabilității**:
Acest document a fost tradus folosind serviciul de traducere AI [Co-op Translator](https://github.com/Azure/co-op-translator). În timp ce ne străduim pentru acuratețe, vă rugăm să rețineți că traducerile automate pot conține erori sau inexactități. Documentul original în limba sa nativă trebuie considerat sursa autorizată. Pentru informații critice, se recomandă traducerea profesională realizată de un om. Nu ne asumăm responsabilitatea pentru eventualele neînțelegeri sau interpretări greșite care decurg din utilizarea acestei traduceri.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->