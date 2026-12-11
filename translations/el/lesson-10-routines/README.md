# Μάθημα 10: Εκτέλεση agents βάσει προγράμματος ή συμβάντος με ρουτίνες (προεπισκόπηση)

> **Προεπισκόπηση.** Οι ρουτίνες και η επέκταση `azd ai routine` βρίσκονται σε προεπισκόπηση και ενδέχεται να αλλάξουν. Αυτό το μάθημα ελέγχθηκε με βάση το Microsoft Learn και την ενεργή υπηρεσία στις 10 Δεκεμβρίου 2026 (`azure.ai.routines` 1.0.0, `azure-ai-projects` 2.11.0).

Μέχρι τώρα ξεκινούσατε οι ίδιοι κάθε εκτέλεση agent. Μια **ρουτίνα** λέει στο Microsoft Foundry να καλεί έναν agent για εσάς όταν ενεργοποιείται ένα έναυσμα: σε συγκεκριμένη ώρα, βάσει προγράμματος cron ή όταν φτάνει ένα συμβάν. Σε αυτό το μάθημα δημιουργείτε έναν απλό agent «σύνοψης καθημερινής σύσκεψης», τον εκτελείτε με μια εφάπαξ ρουτίνα και μια ρουτίνα cron, επιθεωρείτε τις εκτελέσεις και διαγράφετε τα πάντα.

## Τι έχει επικυρωθεί

| Μέρος | Κατάσταση |
|------|--------|
| Δοκιμές χωρίς σύνδεση (`tests/test_routines.py`): σχήμα YAML, ελάχιστο διάστημα cron, βοηθητική λογική, εντολές README, χωρίς αναγνωριστικά | Επιτυχία τοπικά· το CI εκτελεί τις δοκιμές σε κάθε αίτημα έλξης |
| Δημιουργία του agent και των ρουτινών με το Python SDK· ενεργοποιήθηκαν και ολοκληρώθηκαν τόσο μια εφάπαξ ρουτίνα όσο και μια `*/5` ρουτίνα cron `enable`, `disable`, `dispatch`, `list`, `delete` | Ζωντανή εκτέλεση στις 10 Δεκεμβρίου 2026 |
| `azd ai routine create --file`, `show`, `delete` | Ζωντανή εκτέλεση. `list` επέστρεψε «Δεν βρέθηκαν ρουτίνες» ενώ υπήρχαν ρουτίνες· χρησιμοποιήστε το SDK `list` (δείτε [Αντιμετώπιση προβλημάτων](#troubleshooting)) |
| Ανάγνωση της απάντησης του agent για εκτέλεση ρουτίνας | **Δεν επαληθεύτηκε.** Η εγγραφή εκτέλεσης παρέχει ένα `response_id`, αλλά η ανάκτησή του από το Responses API επέστρεψε 404 στη δοκιμή μας |
| Εναύσματα συμβάντων (`github_issue`, Teams `custom`) | **Δεν εκτελέστηκε.** Απαιτούν σύνδεση με GitHub ή Teams· περιγράφονται μόνο βάσει του Learn |
| `azd ai routine update`, και `create` με `--trigger/--at/--time-zone` σημαίες | **Δεν εκτελέστηκε ζωντανά** |

## Στόχοι μάθησης

- Εξηγήστε τι είναι μια ρουτίνα και τι δεν είναι.
- Επιλέξτε ένα έναυσμα (εφάπαξ, επαναλαμβανόμενο, συμβάν) και τηρήστε τους περιορισμούς του.
- Γράψτε μια ρουτίνα σε αρχείο YAML ή δημιουργήστε την από τη γραμμή εντολών ή με Python.
- Διαβάστε το ιστορικό εκτελέσεων, θέστε σε παύση μια ρουτίνα και **διαγράψτε την** ώστε να σταματήσει να καταναλώνει tokens.

## Προαπαιτούμενα

- Μαθήματα 1-2 (ένας agent προτροπών) και, για την φιλοξενούμενη περίπτωση, [Μάθημα 4](../lesson-4-agentdeployment/README.md) και [Μάθημα 5](../lesson-5-hosted-agents-production/README.md).
- Ένα έργο Microsoft Foundry με `gpt-5.1` ανάπτυξη, σε μια [υποστηριζόμενη περιοχή](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines) (όχι UK West, Switzerland West, Japan West, UAE North ή Norway East).
- Ο ρόλος **Foundry User** ή ανώτερος (στο έργο.) στο έργο.
- Python 3.12+, το Azure CLI (`az login`) και το Azure Developer CLI (`azd`) με την επέκταση routines: `azd ext install azure.ai.routines`.

> **Κόστος.** Μια ρουτίνα συνεχίζει να ενεργοποιείται και κάθε ενεργοποίηση εκτελεί το μοντέλο, μέχρι να τη διαγράψετε. Διαγράψτε κάθε ρουτίνα που δημιουργείτε. Η ενότητα [Εκκαθάριση](#clean-up) πρέπει να βρίσκεται πρώτη στη σκέψη σας, όχι τελευταία.

## 1. Τι είναι μια ρουτίνα

Μια ρουτίνα είναι ένας αποθηκευμένος κανόνας: **ένα έναυσμα** συν **μία ενέργεια**. Όταν ενεργοποιείται το έναυσμα, το Foundry καλεί τον agent σας με την είσοδο που αποθηκεύσατε. Μια ρουτίνα δεν είναι:

| Δεν είναι | Γιατί |
|-----------|-----|
| Μια κλήση [A2A](../lesson-7-multi-agent-a2a/README.md) κλήση | Το A2A είναι ένας agent που καλεί έναν άλλο ενώ περιμένετε. Μια ρουτίνα δεν έχει καλούντα: καλών είναι η πλατφόρμα, αργότερα. |
| Μια εργασία CI ή cron στον υπολογιστή σας | Εκτελείται στο Foundry, με την ταυτότητα του agent, ακόμη κι όταν ο φορητός υπολογιστής σας είναι κλειστός. |
| Ο εσωτερικός βρόχος του φιλοξενούμενου agent | Ένας φιλοξενούμενος agent εκτελεί τον κώδικά σας όταν καλείται. Μια ρουτίνα αποφασίζει *πότε* θα τον καλέσει. Το εργαλείο υπενθύμισης, που διατίθεται μόνο για φιλοξενούμενους agents, επιτρέπει σε έναν agent να προγραμματίζει τον εαυτό του. |

### Εναύσματα

| Έναυσμα `type` | Ενεργοποίηση | Περιορισμοί |
|----------------|-------|--------|
| `schedule` | Σε έκφραση cron 5 πεδίων | Τουλάχιστον 5 λεπτά μεταξύ εκτελέσεων (η υπηρεσία απορρίπτει `*/2 * * * *`); `time_zone` απαιτείται (όνομα IANA ή Windows) |
| `timer` | Μία φορά, σε ώρα ISO 8601 με μετατόπιση UTC | Εφάπαξ· δεν επαναλαμβάνεται |
| `github_issue` | Όταν ανοίγεται ή κλείνει ένα ζήτημα | Απαιτεί σύνδεση GitHub, κάτοχο, αποθετήριο και `issue_event` |
| `custom` (Teams) | Σε νέο μήνυμα καναλιού | Απαιτεί σύνδεση Teams και στοιχεία καναλιού |

### Ενέργεια, είσοδος και ταυτότητα

- Η ενέργεια είναι `invoke_agent_responses_api` (πρωτόκολλο Responses) ή `invoke_agent_invocations_api`. Ορίστε τον στόχο με ακριβώς ένα από τα `agent_name` ή `agent_endpoint_id`. Οι agents προτροπών και φιλοξενούμενοι agents λειτουργούν· οι agents ροής εργασιών όχι.
- `input` είναι αυτό που λαμβάνει ο agent. Για τα εναύσματα συμβάντων, το ωφέλιμο φορτίο του συμβάντος αντικαθιστά αυτήν την είσοδο.
- Από προεπιλογή, η ρουτίνα εκτελείται με την **ταυτότητα του agent**. `authorization.identity: creator` την εκτελεί ως εσάς, αλλά μπορείτε να το ορίσετε μόνο κατά τη δημιουργία της ρουτίνας.
- Οι αποτυχημένες αποστολές επαναλαμβάνονται (έως και 5 προσπάθειες). Μια εκτέλεση επισημαίνεται ως ολοκληρωμένη όταν το τελικό σημείο του agent αποδεχτεί την κλήση με κατάσταση 2xx, όχι όταν ο agent ολοκληρώσει την εργασία του.

### Αρχείο YAML ή γραμμή εντολών;

| Χρησιμοποιήστε | Πότε |
|-----|------|
| Ένα αρχείο YAML (`--file`, ή `manage_routines.py create FILE`) | Ελέγξιμο, επαναλήψιμο, αποθηκεύεται στον έλεγχο πηγαίου κώδικα |
| Σημαίες (`azd ai routine create --trigger ...`) | Ένα γρήγορο πείραμα |

**Τα ονόματα πεδίων διαφέρουν ανά εργαλείο.** Τα αρχεία στο [`routines/`](../../../lesson-10-routines/routines) χρησιμοποιούν ονόματα camelCase `azd` αναμένει (`cronExpression`, `timeZone`, `agentName`). `azd` απορρίφθηκε snake_case στο `--file` στη δοκιμή μας. Το REST API και το Python SDK χρησιμοποιούν snake_case (`cron_expression`), επομένως `manage_routines.py` κάνει τη μετατροπή για εσάς.

## 2. Δημιουργία του agent-στόχου

Ο agent του δείγματος περιλαμβάνει μόνο οδηγίες: μετατρέπει μερικές σημειώσεις σε σύνοψη καθημερινής σύσκεψης με τρία σημεία. Ορίστε το τελικό σημείο και, στη συνέχεια, δημιουργήστε τον.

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

## 3. Προεπισκόπηση ρουτίνας χωρίς αποστολή

`--dry-run` επικυρώνει το αρχείο (ελάχιστο διάστημα cron, ζώνη ώρας, ένα έναυσμα, ένα πεδίο agent) και εμφανίζει το σώμα SDK. Δεν δημιουργείται τίποτα.

```powershell
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

```bash
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

## 4. Εκτέλεση μία φορά, σε πέντε λεπτά από τώρα

`--run-in-minutes` αντικαθιστά την ημερομηνία-θέση του αρχείου με «τώρα συν N λεπτά» σε UTC.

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

Αμέσως μετά τη δημιουργία, `runs` εμφανίζεται ήδη μία εκτέλεση, `Running` στη φάση `queued`. Εκτελέστε το ξανά αφού παρέλθει η ώρα: γίνεται `Finished` / `completed`, με `attempt_source` `timer_delivery`, ένα `response_id` και ένα `task_id`. Στη δοκιμή μας, η εκτέλεση ολοκληρώθηκε περίπου ένα δευτερόλεπτο μετά την ώρα ενεργοποίησής της.

Ενεργοποιήστε μια ρουτίνα κατ' απαίτηση με `dispatch`· η είσοδος ισχύει μόνο για αυτήν την εκτέλεση:

```powershell
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

```bash
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

## 5. Εκτέλεση βάσει προγράμματος και, στη συνέχεια, παύση

Δημιουργήστε τη ρουτίνα για τις καθημερινές, εμφανίστε τη λίστα και, στη συνέχεια, απενεργοποιήστε την και ενεργοποιήστε την ξανά. Μια απενεργοποιημένη ρουτίνα δεν ενεργοποιείται ποτέ.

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

Τα δύο `*.disabled.yaml` αρχεία εμφανίζουν ρουτίνες που δημιουργήθηκαν με `enabled: false`: μια σύνοψη Παρασκευής και μία που χρησιμοποιεί `authorization.identity: creator`. Δημιουργήστε τις απενεργοποιημένες, διαβάστε τις με `show`, και ενεργοποιήστε τις μόνο όταν το εννοείτε.

## 6. Το ίδιο με `azd`

`azd` διαβάζει τα ίδια αρχεία. Οι εντολές χρειάζονται ένα τελικό σημείο έργου (`-p`, ή `azd ai project set`) και μια συνδεδεμένη `az` συνεδρία. Σε αργό μηχάνημα, η πρώτη κλήση μπορεί να αποτύχει με σφάλμα σύνδεσης μέχρι να αποθηκευτεί στην cache το διακριτικό Azure CLI· εκτελέστε το `az account get-access-token` μία φορά και δοκιμάστε ξανά.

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

Οι σημαίες είναι για γρήγορα πειράματα, για παράδειγμα `azd ai routine create NAME --trigger recurring --cron "0 9 * * 1-5" --time-zone UTC --action agent-response --agent-name standup-digest --enabled=false`. Ο τύπος εναύσματος, ο τύπος ενέργειας και η ταυτότητα αποστολής μπορούν να οριστούν μόνο κατά τη δημιουργία· `update` αλλάζει τα υπόλοιπα. Εκτελέστε `azd ai routine create --help` για τον πλήρη κατάλογο.

## Εκκαθάριση

Διαγράψτε πρώτα τις **ρουτίνες και μετά τον agent**. Μια ρουτίνα που παραμένει ενεργή συνεχίζει να καλεί έναν agent που δεν υπάρχει πια ή, αν εξακολουθεί να υπάρχει, συνεχίζει να καταναλώνει tokens. Για ονόματα που δεν δημιουργήθηκαν ποτέ απλώς αναφέρεται «δεν βρέθηκε».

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

`list` πρέπει να μην εμφανίζει τίποτα δικό σας πριν διαγράψετε τον agent.

## Δοκιμή των τμημάτων χωρίς σύνδεση

Από τη ρίζα του αποθετηρίου: `python -m unittest discover -v -s tests -p test_routines.py`. Δεν χρειάζεται πρόσβαση στο Azure.

## Αντιμετώπιση προβλημάτων

| Σύμπτωμα | Αιτία και διόρθωση |
|---------|---------------|
| `must not run more frequently than once every 5 minutes` | Διάστημα cron μικρότερο από 5 λεπτά. Χρησιμοποιήστε `*/5` ή μεγαλύτερο. |
| `routine property "...cron_expression" is not supported; use "cronExpression"` | Δώσατε στην εντολή `azd` create ένα snake_case αρχείο. Χρησιμοποιήστε camelCase ή δημιουργήστε το με `manage_routines.py`. |
| `azd` αποτυγχάνει με `AzureDeveloperCLICredential: exit status 1` | Αργή `az` ανάκτηση διακριτικού. Εκτελέστε `az account get-access-token` μία φορά και, στη συνέχεια, δοκιμάστε ξανά. |
| `azd ai routine list` αναφέρει «Δεν βρέθηκαν ρουτίνες» | Παρατηρήθηκε στην έκδοση 1.0.0 ενώ η υπηρεσία είχε ρουτίνες. Χρησιμοποιήστε `python manage_routines.py list`. |
| Μια εφάπαξ ρουτίνα δεν ενεργοποιείται ποτέ | `at` είναι στο παρελθόν, δεν έχει μετατόπιση UTC ή η ρουτίνα είναι απενεργοποιημένη. |
| 404 κατά την ανάκτηση της `response_id` | Παρατηρήθηκε στη δοκιμή μας· διαβάστε την εγγραφή εκτέλεσης από `runs` αντί γι' αυτό. |
| Σφάλμα δικαιωμάτων | Χρειάζεστε τον ρόλο Foundry User ή ανώτερο στο έργο. |

## Επόμενα βήματα

- Παρακολουθήστε τις εκτελέσεις ρουτινών, το κόστος και τις αποτυχίες στο [Μάθημα 12: Παρακολούθηση παραγωγής](../lesson-12-production-monitoring/README.md).
- Συγκρίνετε με κλήσεις agent προς agent στο [Μάθημα 7: A2A](../lesson-7-multi-agent-a2a/README.md).

## Πηγές

- [Εκτέλεση agents με routines (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines)
- [Εργαλείο υπενθύμισης για φιλοξενούμενους agents (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/reminder-tool)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Αποποίηση ευθυνών**:
Αυτό το έγγραφο έχει μεταφραστεί χρησιμοποιώντας την υπηρεσία μετάφρασης με τεχνητή νοημοσύνη [Co-op Translator](https://github.com/Azure/co-op-translator). Ενώ επιδιώκουμε την ακρίβεια, παρακαλούμε να έχετε υπόψη ότι οι αυτοματοποιημένες μεταφράσεις ενδέχεται να περιέχουν λάθη ή ανακρίβειες. Το πρωτότυπο έγγραφο στη μητρική του γλώσσα πρέπει να θεωρείται η αυθεντική πηγή. Για κρίσιμες πληροφορίες, συνιστάται επαγγελματική ανθρώπινη μετάφραση. Δεν φέρουμε ευθύνη για τυχόν παρεξηγήσεις ή λανθασμένες ερμηνείες που προκύπτουν από τη χρήση αυτής της μετάφρασης.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->