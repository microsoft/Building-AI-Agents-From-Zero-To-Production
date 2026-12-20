# Lecția 10: Rulați agenți după un program sau la un eveniment cu rutine (previzualizare)

> **Previzualizare.** Rutinele și extensia `azd ai routine` sunt în previzualizare și se pot schimba. Această lecție a fost verificată pe baza Microsoft Learn și a serviciului live la 10 decembrie 2026 (`azure.ai.routines` 1.0.0, `azure-ai-projects` 2.11.0).

Până acum, ați pornit singuri fiecare rulare de agent. O **rutină** îi spune Microsoft Foundry să invoce un agent pentru dvs. atunci când se declanșează un declanșator: la o anumită oră, după un program cron sau când sosește un eveniment. În această lecție creați un mic agent „rezumat al ședinței zilnice”, îl rulați cu o rutină unică și una cron, inspectați rulările și ștergeți totul.

## Ce este validat

| Parte | Stare |
|------|--------|
| Teste offline (`tests/test_routines.py`): schema YAML, intervalul cron minim, logica funcțiilor auxiliare, comenzile README, fără identificatori | Trec local; CI le rulează la fiecare solicitare de extragere |
| Crearea agentului și a rutinelor cu SDK-ul Python; o rutină unică și o rutină `*/5` cron s-au declanșat și s-au încheiat fiecare; `enable`, `disable`, `dispatch`, `list`, `delete` | Rulare live la 10 decembrie 2026 |
| `azd ai routine create --file`, `show`, `delete` | Rularea live `list` a returnat „No routines found” deși existau rutine; folosiți SDK-ul `list` (consultați [Depanarea](#troubleshooting)) |
| Citirea răspunsului agentului pentru o rulare de rutină | **Neverificat.** Înregistrarea rulării oferă un `response_id`, dar încercarea de a-l prelua din Responses API a returnat 404 în testul nostru |
| Declanșatoare de evenimente (`github_issue`Teams `custom`) | **Nu a fost rulat.** Necesită o conexiune la GitHub sau Teams; sunt descrise numai pe baza Learn |
| `azd ai routine update`, și `create` cu `--trigger/--at/--time-zone` opțiuni | **Nerulat live** |

## Obiective de învățare

- Explicați ce este o rutină și ce nu este.
- Alegeți un declanșator (unic, recurent, bazat pe eveniment) și respectați-i limitele.
- Scrieți o rutină într-un fișier YAML sau creați-o din linia de comandă ori cu Python.
- Consultați istoricul rulărilor, puneți o rutină pe pauză și **ștergeți-o** pentru a opri consumul de tokenuri.

## Cerințe preliminare

- Lecțiile 1–2 (un agent bazat pe prompt) și, pentru cazul găzduit, [Lecția 4](../lesson-4-agentdeployment/README.md) și [Lecția 5](../lesson-5-hosted-agents-production/README.md).
- Un proiect Microsoft Foundry cu o `gpt-5.1` implementare, într-o [regiune acceptată](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines) (nu UK West, Switzerland West, Japan West, UAE North sau Norway East).
- Rolul **Foundry User** sau superior (sau superior) în proiect.
- Python 3.12+, Azure CLI (`az login`) și Azure Developer CLI (`azd`) cu extensia routines: `azd ext install azure.ai.routines`.

> **Costuri.** O rutină continuă să se declanșeze, iar fiecare declanșare rulează modelul, până când o ștergeți. Ștergeți toate rutinele pe care le creați. Secțiunea [Curățarea](#clean-up) trebuie să vă vină în minte de la început, nu la final.

## 1. Ce este o rutină

O rutină este o regulă salvată: **un declanșator** plus **o acțiune**. Când se declanșează, Foundry apelează agentul cu intrarea salvată de dvs. O rutină nu este:

| Nu este | De ce |
|-----------|-----|
| Un apel [A2A](../lesson-7-multi-agent-a2a/README.md) de apel | A2A este un agent care apelează un altul în timp ce așteptați. O rutină nu are apelant: platforma este apelantul, mai târziu. |
| O lucrare CI sau un cron de pe mașina dvs. | Rulează în Foundry, cu identitatea agentului, chiar și când laptopul dvs. este oprit. |
| Bucla proprie a agentului găzduit | Un agent găzduit rulează codul dvs. atunci când este apelat. O rutină decide *când* să-l apeleze. Instrumentul de mementouri disponibil numai pentru agenții găzduiți permite unui agent să-și programeze singur rulările. |

### Declanșatoare

| Declanșator `type` | Se declanșează | Limite |
|----------------|-------|--------|
| `schedule` | Pe baza unei expresii cron cu 5 câmpuri | Cel puțin 5 minute între rulări (serviciul respinge `*/2 * * * *`); `time_zone` obligatoriu (Numele IANA sau Windows) |
| `timer` | O singură dată, la o oră ISO 8601 cu un decalaj UTC | O singură execuție; nu se repetă |
| `github_issue` | Când o problemă este deschisă sau închisă | Necesită o conexiune GitHub, un proprietar, un depozit și `issue_event` |
| `custom` (Teams) | La un mesaj nou pe canal | Necesită o conexiune Teams și detaliile canalului |

### Acțiune, intrare și identitate

- Acțiunea este `invoke_agent_responses_api` (protocolul Responses) sau `invoke_agent_invocations_api`. Specificați ținta folosind exact unul dintre `agent_name` sau `agent_endpoint_id`. Agenții bazați pe prompt și cei găzduiți funcționează; agenții de flux de lucru nu.
- `input` este ceea ce primește agentul. Pentru declanșatoarele de evenimente, încărcătura utilă a evenimentului o înlocuiește.
- În mod implicit, rutina rulează cu **identitatea agentului**. `authorization.identity: creator` o rulează ca dvs., dar puteți seta acest lucru numai când creați rutina.
- Expedierile nereușite sunt reîncercate (de până la 5 ori). O rulare este marcată ca finalizată când punctul final al agentului acceptă apelul cu un cod de stare 2xx, nu când agentul își încheie activitatea.

### Fișier YAML sau linie de comandă?

| Folosiți | Când |
|-----|------|
| Un fișier YAML (`--file`, sau `manage_routines.py create FILE`) | Poate fi revizuit și reutilizat; se păstrează în controlul versiunilor |
| Opțiuni (`azd ai routine create --trigger ...`) | Un experiment rapid |

**Numele câmpurilor diferă în funcție de instrument.** Fișierele din [`routines/`](../../../lesson-10-routines/routines) folosesc numele camelCase `azd` se așteaptă la (`cronExpression`, `timeZone`, `agentName`). `azd` respins snake_case în `--file` în testul nostru. REST API și SDK-ul Python folosesc snake_case (`cron_expression`), așa că `manage_routines.py` face conversia pentru dvs.

## 2. Creați agentul țintă

Agentul din exemplu conține doar instrucțiuni: transformă câteva notițe într-un rezumat al ședinței zilnice, în trei puncte. Setați punctul final, apoi creați agentul.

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

## 3. Previzualizați o rutină fără a o trimite

`--dry-run` validează fișierul (intervalul cron minim, fusul orar, un declanșator, un câmp de agent) și afișează corpul SDK-ului. Nu se creează nimic.

```powershell
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

```bash
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

## 4. Rulați o dată, peste cinci minute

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

Imediat după creare, `runs` afișează deja o rulare, `Running` în faza `queued`. Rulați-o din nou după ce trece ora: devine `Finished` / `completed`, cu `attempt_source` `timer_delivery`, un `response_id` și un `task_id`. În testul nostru, rularea s-a încheiat la aproximativ o secundă după ora declanșării.

Declanșați o rutină la cerere cu `dispatch`; intrarea se aplică numai acestei rulări:

```powershell
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

```bash
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

## 5. Rulați după un program, apoi puneți pe pauză

Creați rutina pentru zilele lucrătoare, listați-o, apoi dezactivați-o și reactivați-o. O rutină dezactivată nu se declanșează niciodată.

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

Cele două `*.disabled.yaml` fișiere prezintă rutine create cu `enabled: false`: un rezumat de vineri și una care folosește `authorization.identity: creator`. Creați-le dezactivate, citiți-le cu `show`, apoi activați-le numai când este cazul.

## 6. Același lucru cu `azd`

`azd` citește aceleași fișiere. Comenzile necesită un punct final de proiect (`-p`, sau `azd ai project set`) și o sesiune autentificată `az` . Pe o mașină lentă, primul apel poate eșua cu o eroare de autentificare până când tokenul Azure CLI este memorat în cache; rulați `az account get-access-token` o dată și reîncercați.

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

Opțiunile sunt pentru experimente rapide, de exemplu `azd ai routine create NAME --trigger recurring --cron "0 9 * * 1-5" --time-zone UTC --action agent-response --agent-name standup-digest --enabled=false`. Tipul declanșatorului, tipul acțiunii și identitatea expedierii pot fi setate numai la creare; `update` modifică restul. Rulați `azd ai routine create --help` pentru lista completă.

## Curățare

Ștergeți **mai întâi rutinele, apoi agentul**. O rutină rămasă continuă să apeleze un agent care nu mai există sau continuă să consume tokenuri dacă acesta există. Numele pentru care nu s-a creat nimic vor afișa pur și simplu „not found”.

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

`list` ar trebui să nu mai afișeze nimic de-al dvs. înainte să ștergeți agentul.

## Testați componentele offline

Din rădăcina depozitului: `python -m unittest discover -v -s tests -p test_routines.py`. Nu necesită acces la Azure.

## Depanarea

| Simptom | Cauză și soluție |
|---------|---------------|
| `must not run more frequently than once every 5 minutes` | Intervalul cron este mai mic de 5 minute. Folosiți `*/5` sau un interval mai mare. |
| `routine property "...cron_expression" is not supported; use "cronExpression"` | Ați dat comenzii `azd` de creare un snake_case fișier. Folosiți camelCase sau creați-l cu `manage_routines.py`. |
| `azd` eșuează cu `AzureDeveloperCLICredential: exit status 1` | Preluarea lentă a `az` tokenului. Rulați `az account get-access-token` o dată, apoi reîncercați. |
| `azd ai routine list` afișează „No routines found” | Observat în versiunea 1.0.0, deși serviciul avea rutine. Folosiți `python manage_routines.py list`. |
| O rutină unică nu se declanșează niciodată | `at` este în trecut, nu are un decalaj UTC sau rutina este dezactivată. |
| 404 la preluarea `response_id` | Observat în testul nostru; citiți în schimb înregistrarea rulării din `runs` . |
| Eroare de permisiune | Aveți nevoie de rolul Foundry User sau de unul superior în proiect. |

## Pașii următori

- Urmăriți rulările, costurile și erorile rutinelor în [Lecția 12: monitorizarea producției](../lesson-12-production-monitoring/README.md).
- Comparați cu apelurile agent-la-agent în [Lecția 7: A2A](../lesson-7-multi-agent-a2a/README.md).

## Surse

- [Rulați agenți cu rutine (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines)
- [Instrumentul de mementouri pentru agenții găzduiți (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/reminder-tool)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Declinare a responsabilității**:
Acest document a fost tradus folosind serviciul de traducere AI [Co-op Translator](https://github.com/Azure/co-op-translator). În timp ce ne străduim pentru acuratețe, vă rugăm să rețineți că traducerile automate pot conține erori sau inexactități. Documentul original în limba sa nativă trebuie considerat sursa autorizată. Pentru informații critice, se recomandă traducerea profesională realizată de un om. Nu ne asumăm responsabilitatea pentru eventualele neînțelegeri sau interpretări greșite care decurg din utilizarea acestei traduceri.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->