# Μάθημα 12: Παρακολούθηση agents σε παραγωγή (ιχνηλάτηση, KQL, συνεχής αξιολόγηση)

> **Κατάσταση:** ελέγχθηκε στις 10 Δεκεμβρίου 2026. Η ιχνηλάτηση από την πλευρά του διακομιστή είναι γενικά διαθέσιμη· η ιχνηλάτηση από την πλευρά του πελάτη
> η ιχνηλάτηση, η συνεχής αξιολόγηση και οι Ειδοποιήσεις αξιολόγησης είναι σε **(προεπισκόπηση)**. Τα βήματα που εκτελέστηκαν
> σε ένα ενεργό έργο Microsoft Foundry παρατίθενται στην ενότητα **Τι έχει επικυρωθεί**.

[Το μάθημα 3](../lesson-3-agent-evals/README.md) σας έμαθε να αξιολογείτε έναν agent πριν από την κυκλοφορία του και
παρουσίασε την παρατηρησιμότητα. Αυτό το μάθημα αφορά **τη λειτουργία μετά την κυκλοφορία**: μαθαίνετε τι βιώνουν οι πραγματικοί χρήστες
πόσο γρήγορη και δαπανηρή είναι και αν υποβαθμίζεται η ποιότητα, χωρίς να διαβάζετε αρχεία καταγραφής με μη αυτόματο τρόπο.

## Τι θα μάθετε

- Συνδέστε έναν πόρο **Application Insights** βασισμένο σε χώρο εργασίας σε ένα έργο Foundry, ώστε κάθε εκτέλεση agent να παράγει ίχνη.
- Προσθέστε **ιχνηλάτηση από την πλευρά του πελάτη** (σε προεπισκόπηση) ώστε ο δικός σας κώδικας και η εκτέλεση του agent να μοιράζονται το ίδιο αναγνωριστικό ίχνους.
- Υποβάλετε ερωτήματα στα δεδομένα τηλεμετρίας με **KQL**: για πρόσφατες εκτελέσεις, εκατοστημόρια καθυστέρησης, ποσοστό σφαλμάτων, χρήση διακριτικών και κόστος.
- Επισυνάψτε έναν **κανόνα συνεχούς αξιολόγησης** (σε προεπισκόπηση) ώστε να βαθμολογείται αυτόματα ένα δείγμα ζωντανών απαντήσεων και, στη συνέχεια, να εξετάζετε τις βαθμολογίες.
- Μάθετε τι `azd ai agent monitor` κάνει (μόνο για agent που φιλοξενούνται) και σε ποιο σημείο εντάσσονται οι ειδοποιήσεις.

## Προαπαιτούμενα

- Ολοκληρωμένα τα μαθήματα 1–3· ένα έργο Microsoft Foundry με `gpt-5.1` ανάπτυξη· `az login` ολοκληρωμένο.
- Python 3.12+ και `pip install -r requirements.txt` στη ρίζα του αποθετηρίου, καθώς και
  `pip install -r lesson-12-production-monitoring/requirements.txt`.
- Δικαιώματα δημιουργίας πόρου Application Insights και χώρου εργασίας Log Analytics, **Log Analytics Reader**
  σε αυτά για την εκτέλεση ερωτημάτων, και **Foundry User** για την ταυτότητα διαχειριζόμενης υπηρεσίας του έργου (που απαιτείται από τους κανόνες αξιολόγησης).
- `cp lesson-12-production-monitoring/.env.example lesson-12-production-monitoring/.env` και συμπληρώστε τα placeholders.

## 1. Συνδέστε το Application Insights στο έργο

Δημιουργήστε έναν χώρο εργασίας Log Analytics και έναν πόρο Application Insights βασισμένο σε χώρο εργασίας και, στη συνέχεια, συνδέστε τον:
στην πύλη Foundry επιλέξτε **Λειτουργία > Διαχείριση** (ή **Δημιουργία > Agents > Ίχνη**) και **Σύνδεση** ενός πόρου
Application Insights. Στη συνέχεια, τα ίχνη από την πλευρά του διακομιστή για agents προτροπών και φιλοξενούμενους agents διαβιβάζονται αυτόματα·
δεν χρειάζεται να προσθέσετε κώδικα.

Η πύλη το κάνει αυτό με ένα κλικ. Για να το δημιουργήσετε με script, δημιουργήστε τους πόρους με `az`, και, στη συνέχεια, προσθέστε μια σύνδεση έργου
κατηγορίας `AppInsights` (η σύνδεση είναι θυγατρική του έργου στο ARM):

```powershell
az monitor log-analytics workspace create -g <rg> -n <workspace>
az monitor app-insights component create -g <rg> -a <app-insights> -l <region> --workspace <workspace-id> --kind web
az monitor app-insights component show -g <rg> -a <app-insights> --query connectionString -o tsv
```

```bash
az monitor log-analytics workspace create -g <rg> -n <workspace>
az monitor app-insights component create -g <rg> -a <app-insights> -l <region> --workspace <workspace-id> --kind web
az monitor app-insights component show -g <rg> -a <app-insights> --query connectionString -o tsv
```

Τοποθετήστε τη συμβολοσειρά σύνδεσης στο `.env` ως `APPLICATIONINSIGHTS_CONNECTION_STRING` και το αναγνωριστικό ARM του στοιχείου ως
`APPINSIGHTS_RESOURCE_ID`. Κατά τη δημιουργία του πόρου App Insights δημιουργείται επίσης ένας κανόνας ειδοποίησης *Failure Anomalies* έξυπνου ανιχνευτή
στην ομάδα πόρων σας· μην ξεχάσετε να τον συμπεριλάβετε στον [Καθαρισμό](#clean-up).

## 2. Δημιουργήστε τον agent και εκπέμψτε ίχνη

```powershell
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

```bash
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

`enable_tracing.py` (ιχνηλάτηση από την πλευρά του πελάτη, **σε προεπισκόπηση**) διαμορφώνει τον εξαγωγέα Azure Monitor, υποβάλλει τρεις
ερωτήσεις μέσω του endpoint Responses του έργου και εκτυπώνει ένα **Αναγνωριστικό ίχνους**. Τα αιτήματα πρέπει να περνούν από το
endpoint του έργου με ένα `agent_reference`, διαφορετικά η συνεχής αξιολόγηση δεν μπορεί να τα δει.
Οι προτροπές και οι απαντήσεις **δεν** καταγράφονται, εκτός αν περάσετε `--record-content`· χρησιμοποιήστε το μόνο κατά την ανάπτυξη.
`--entra-auth` εξάγει δεδομένα με την ταυτότητα Entra σας αντί για το κλειδί της συμβολοσειράς σύνδεσης (δεν επαληθεύτηκε σε ζωντανή εκτέλεση).

Χρειάζονται λίγα λεπτά για να εμφανιστούν τα δεδομένα τηλεμετρίας στο Application Insights. Περιμένετε μία φορά και, στη συνέχεια, εκτελέστε το ερώτημα. Αμέσως μετά τη
σύνδεση του Application Insights, η υπηρεσία μπορεί να χρειαστεί αρκετά λεπτά για να αρχίσει να δρομολογεί σε αυτό τα spans από την πλευρά του διακομιστή:
στον ζωντανό έλεγχο, οι τρεις πρώτες εκτελέσεις που έγιναν αμέσως μετά τη σύνδεση παρήγαγαν μόνο spans από την πλευρά του πελάτη, ενώ
οι μεταγενέστερες εκτελέσεις παρήγαγαν και τα δύο. Αν λείπουν τα spans από την πλευρά του διακομιστή, υποβάλετε περισσότερες ερωτήσεις αφού περιμένετε λίγο.

## 3. Υποβάλετε ερωτήματα στα δεδομένα τηλεμετρίας με KQL

```powershell
python lesson-12-production-monitoring/query_traces.py runs --limit 10
python lesson-12-production-monitoring/query_traces.py trace <trace-id>
python lesson-12-production-monitoring/query_traces.py latency --hours 24
python lesson-12-production-monitoring/query_traces.py errors --hours 24
python lesson-12-production-monitoring/query_traces.py tokens --hours 168 --input-price 1.25 --output-price 10
python lesson-12-production-monitoring/query_traces.py volume --hours 168
```

```bash
python lesson-12-production-monitoring/query_traces.py runs --limit 10
python lesson-12-production-monitoring/query_traces.py trace <trace-id>
python lesson-12-production-monitoring/query_traces.py latency --hours 24
python lesson-12-production-monitoring/query_traces.py errors --hours 24
python lesson-12-production-monitoring/query_traces.py tokens --hours 168 --input-price 1.25 --output-price 10
python lesson-12-production-monitoring/query_traces.py volume --hours 168
```

Οι παραπάνω τιμές τιμών είναι placeholders· χρησιμοποιήστε τις τρέχουσες τιμές από τη σελίδα τιμολόγησης του Foundry.
Τα spans του agent καταλήγουν στον πίνακα `dependencies` . Τα πεδία που χρησιμοποιούν τα ερωτήματα, τα οποία παρατηρήθηκαν όλα σε ζωντανή εκτέλεση:

| Πεδίο στο `customDimensions` | Σημασία |
|---|---|
| `gen_ai.operation.name` | `invoke_agent`, `chat`, `execute_tool`, `create_conversation` |
| `gen_ai.agent.name`, `gen_ai.agent.version` | Ποιος agent και ποια έκδοση παρήγαγαν το span |
| `gen_ai.request.model`, `gen_ai.response.model` | Το μοντέλο που ζητήθηκε και το μοντέλο που απάντησε (η απάντηση φέρει επίθημα ημερομηνίας) |
| `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens` | Διακριτικά ανά κλήση μοντέλου, σε `chat` spans |
| `gen_ai.conversation.id`, `gen_ai.response.id` | Συσχετίστε ένα ίχνος με μια συνομιλία ή μια απάντηση |

Δύο πράγματα που εκπλήσσουν τον κόσμο:

- **Κάθε εκτέλεση εμφανίζεται δύο φορές.** Η υπηρεσία εκπέμπει `invoke_agent <name>:<version>` και, με ιχνηλάτηση από την πλευρά του πελάτη,
  η διεργασία σας εκπέμπει `invoke_agent <name>`. Το span της υπηρεσίας έχει `gen_ai.agent.version`· τα ερωτήματα εκτέλεσης, όγκου και
  σφαλμάτων διατηρούν μόνο αυτό, ώστε κάθε εκτέλεση να μετριέται μία φορά.
- **Τα ονόματα μοντέλων φέρουν επίθημα ημερομηνίας** (για παράδειγμα `gpt-5.1-2025-11-13`), επομένως ομαδοποιήστε ανά μοντέλο και όχι ανά όνομα ανάπτυξης.

Παρατηρήθηκε στη ζωντανή εκτέλεση (3 ερωτήσεις): `chat` p50 περίπου 1,7 δευτ., υπηρεσία `invoke_agent` p50 περίπου 2,5 δευτ. και
266 διακριτικά εισόδου συν 505 διακριτικά εξόδου. Το ερώτημα σφαλμάτων δεν επέστρεψε γραμμές, επειδή δεν απέτυχε τίποτα. Τα ερωτήματα αποτυχίας κλήσεων εργαλείων
αποτυχίας (`execute_tool`) γράφονται με τον ίδιο τρόπο, αλλά **δεν επαληθεύτηκαν σε ζωντανή εκτέλεση**: ο demo agent δεν διαθέτει εργαλεία.

## 4. Βαθμολογήστε τη ζωντανή κίνηση με συνεχή αξιολόγηση (σε προεπισκόπηση)

```powershell
python lesson-12-production-monitoring/create_evaluation_rule.py evaluators
python lesson-12-production-monitoring/create_evaluation_rule.py continuous --sampling-rate 100 --max-hourly-runs 20
python lesson-12-production-monitoring/enable_tracing.py
python lesson-12-production-monitoring/create_evaluation_rule.py list
python lesson-12-production-monitoring/create_evaluation_rule.py results continuous --limit 5
python lesson-12-production-monitoring/create_evaluation_rule.py pause continuous
python lesson-12-production-monitoring/create_evaluation_rule.py resume continuous
```

```bash
python lesson-12-production-monitoring/create_evaluation_rule.py evaluators
python lesson-12-production-monitoring/create_evaluation_rule.py continuous --sampling-rate 100 --max-hourly-runs 20
python lesson-12-production-monitoring/enable_tracing.py
python lesson-12-production-monitoring/create_evaluation_rule.py list
python lesson-12-production-monitoring/create_evaluation_rule.py results continuous --limit 5
python lesson-12-production-monitoring/create_evaluation_rule.py pause continuous
python lesson-12-production-monitoring/create_evaluation_rule.py resume continuous
```

Ο κανόνας ενεργοποιείται στο `responseCompleted`, δειγματοληπτεί ένα ποσοστό των απαντήσεων (`--sampling-rate`) και περιορίζει το κόστος με
`--max-hourly-runs` (η προεπιλογή της υπηρεσίας είναι 100 εκτελέσεις ανά ώρα). Κάθε απάντηση που δειγματοληπτείται γίνεται μία εκτέλεση αξιολόγησης
που βαθμολογείται από τους αξιολογητές (προεπιλογή: συνάφεια, τήρηση εργασίας, βία). Χρησιμοποιήστε χαμηλό ποσοστό δειγματοληψίας στην πραγματική
κίνηση. Μια `scheduled` παραλλαγή (`--interval-hours`, `--max-traces`) βαθμολογεί πρόσφατα ίχνη με χρονοδιακόπτη· βρίσκεται σε
**προεπισκόπηση** και **δεν επαληθεύτηκε σε ζωντανή εκτέλεση**.

Ζωντανό αποτέλεσμα: τρεις απαντήσεις παρήγαγαν τρεις ολοκληρωμένες εκτελέσεις. Το εκτός θέματος αίτημα, το οποίο ο agent αρνήθηκε σωστά,
βαθμολογήθηκε με 1,0 ως προς τη συνάφεια και δεν πέρασε αυτό το όριο. Αυτό υπενθυμίζει ότι πρέπει να διαβάζετε τις αποτυχίες πριν
ενεργήσετε βάσει αυτών: μια άρνηση μπορεί να είναι η σωστή συμπεριφορά.

**Ποιο API?** Το μάθημα χρησιμοποιεί `openai_client.evals.create` συν `project_client.evaluation_rules.create_or_update`
επειδή αυτό τεκμηριώνεται σήμερα στη σελίδα Learn για τη συνεχή αξιολόγηση. Το OpenAI SDK εμφανίζει ένα
`DeprecationWarning` ότι το Evals API έχει καταργηθεί, ενώ το Learn δεν το αναφέρει. Ελέγξτε ξανά τη σελίδα
πριν βασιστείτε σε αυτό· αυτό το μάθημα δεν εικάζει ποια είναι η αντικατάστασή του.

## 5. Παρακολουθήστε τα ζωντανά αρχεία καταγραφής με `azd ai agent monitor`

Για έναν **φιλοξενούμενο** agent (τα μαθήματα 4, 5 και 8) μπορείτε να μεταδίδετε σε ροή τα αρχεία καταγραφής κοντέινερ:

```powershell
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

```bash
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

Δεν λειτουργεί για τον agent προτροπών αυτού του μαθήματος. Οι σημαίες ελέγχθηκαν με `azd ai agent monitor
--help` (azd agents 1.3.1) αλλά η εντολή **δεν επαληθεύτηκε σε ζωντανή εκτέλεση**.

## 6. Ειδοποιήσεις και πίνακας εργαλείων (τι ακολουθεί)

Δεν επαληθεύτηκε σε ζωντανή εκτέλεση, εκτός από το ότι η δημιουργία του Application Insights δημιουργεί επίσης έναν κανόνα ειδοποίησης *Failure Anomalies* .
Η καρτέλα **Δημιουργία > Agents > Παρακολούθηση** του Foundry εμφανίζει επαναλαμβανόμενες αξιολογήσεις, προγραμματισμένο red teaming (σε προεπισκόπηση)
και Ειδοποιήσεις αξιολόγησης (σε προεπισκόπηση). Οι κανόνες ειδοποιήσεων του Azure Monitor που βασίζονται στα δικά σας ερωτήματα KQL (για παράδειγμα, ποσοστό σφαλμάτων πάνω από
ένα όριο) είναι το επόμενο βήμα· δημιουργήστε τους από τα ερωτήματα στην ενότητα `kql_queries.py`.

## Τι έχει επικυρωθεί

Επικυρώθηκε στις 10 Δεκεμβρίου 2026 με azd agents 1.3.1, azure-ai-projects 2.11.0,
azure-monitor-opentelemetry 1.8.12, azure-monitor-query 2.0.0 και openai 3.63.0, σε ενεργό έργο:
δημιουργία των πόρων, της σύνδεσης έργου, `demo_agent.py create`, `enable_tracing.py`,
`query_traces.py` (`runs`, `volume` και `errors` με το τελικό φίλτρο στο `gen_ai.agent.version`, ελέγχθηκε
έναντι ακατέργαστης καταμέτρησης και των δύο ειδών span· `trace`, `latency` και `tokens` σε προηγούμενη εκτέλεση),
`create_evaluation_rule.py` (αξιολογητές, συνεχής, λίστα, αποτελέσματα, παύση, συνέχιση, διαγραφή) και καθαρισμός.
Το ερώτημα `errors` δεν επέστρεψε γραμμές, επειδή δεν απέτυχε τίποτα, επομένως η διαδρομή αποτυχίας του δεν δοκιμάστηκε σε ζωντανή εκτέλεση.
**Δεν επαληθεύτηκαν σε ζωντανή εκτέλεση:** ο προγραμματισμένος κανόνας, `--entra-auth`, `--record-content`, `azd ai agent monitor`,
τα ερωτήματα αποτυχίας κλήσεων εργαλείων, οι κανόνες ειδοποιήσεων και οι προβολές της πύλης. Οι δοκιμές εκτός σύνδεσης στο
`tests/test_production_monitoring.py` δεν απαιτούν δίκτυο.

## Καθαρισμός

Διαγράψτε με την εξής σειρά. Πρώτα τους προγραμματισμένους κανόνες, ώστε να σταματήσει η χρέωσή τους:

```powershell
python lesson-12-production-monitoring/create_evaluation_rule.py delete continuous
python lesson-12-production-monitoring/demo_agent.py delete
az rest --method delete --url "https://management.azure.com<project-resource-id>/connections/<connection-name>?api-version=2025-06-01"
az resource delete --resource-group <rg> --name "Failure Anomalies - <app-insights>" --resource-type microsoft.alertsmanagement/smartDetectorAlertRules
az monitor app-insights component delete -g <rg> -a <app-insights>
az monitor log-analytics workspace delete -g <rg> -n <workspace> --yes --force true
```

```bash
python lesson-12-production-monitoring/create_evaluation_rule.py delete continuous
python lesson-12-production-monitoring/demo_agent.py delete
az rest --method delete --url "https://management.azure.com<project-resource-id>/connections/<connection-name>?api-version=2025-06-01"
az resource delete --resource-group <rg> --name "Failure Anomalies - <app-insights>" --resource-type microsoft.alertsmanagement/smartDetectorAlertRules
az monitor app-insights component delete -g <rg> -a <app-insights>
az monitor log-analytics workspace delete -g <rg> -n <workspace> --yes --force true
```

## Αντιμετώπιση προβλημάτων

| Σύμπτωμα | Επιδιόρθωση |
|---|---|
| Τα ερωτήματα δεν επιστρέφουν γραμμές | Περιμένετε λίγα λεπτά μετά την εκτέλεση· επιβεβαιώστε το χρονικό διάστημα και `MONITORED_AGENT_NAME`. |
| `Failed to invoke the Azure CLI` | Αργός υπολογιστής· ορίστε `AZURE_CLI_TOKEN_TIMEOUT=600`. |
| Οι εκτελέσεις αξιολόγησης καταλήγουν σε αποτυχία | Καλέστε τον agent μέσω του endpoint Responses του έργου με ένα `agent_reference`. |
| Δεν επιτρέπεται ο κανόνας αξιολόγησης | Εκχωρήστε στην ταυτότητα διαχειριζόμενης υπηρεσίας του έργου τον ρόλο **Foundry User** στον πόρο Foundry. |
| Το ερώτημα δεν επιτρέπεται | Προσθέστε **Log Analytics Reader** (και Privileged Monitoring Data Reader για προστατευμένους πίνακες). |
| HTTP 429 από το API ερωτημάτων | Το βοηθητικό πρόγραμμα περιμένει και επαναλαμβάνει την προσπάθεια· μειώστε το χρονικό διάστημα. |
| Οι μετρήσεις φαίνονται διπλάσιες | Μετράτε τα spans πελάτη και υπηρεσίας· φιλτράρετε με βάση `gen_ai.agent.version`. |

## Πηγές

- [Ρύθμιση ιχνηλάτησης για agents του Foundry](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-setup)
- [Ιχνηλάτηση από την πλευρά του πελάτη (σε προεπισκόπηση)](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-client-side)
- [Συνεχής και προγραμματισμένη αξιολόγηση (σε προεπισκόπηση)](https://learn.microsoft.com/azure/foundry/observability/how-to/continuous-scheduled-evaluation)
- [Πίνακας εργαλείων παρακολούθησης agents](https://learn.microsoft.com/azure/foundry/observability/how-to/how-to-monitor-agents-dashboard)

## Επόμενα βήματα

- Χρησιμοποιήστε αυτά τα σήματα για να βελτιώσετε τον agent στο [Μάθημα 9](../../../lesson-9-agent-optimizer).
- Θέστε τις αξιολογήσεις ως προϋπόθεση για τις εκδόσεις και κυκλοφορήστε με ασφάλεια στο [Μάθημα 13](../../../lesson-13-agent-cicd).
- Προγραμματίστε επαναλαμβανόμενες ή βάσει συμβάντων εκτελέσεις με το [Μάθημα 10: ρουτίνες](../lesson-10-routines/README.md) (σε προεπισκόπηση).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Αποποίηση ευθυνών**:
Αυτό το έγγραφο έχει μεταφραστεί χρησιμοποιώντας την υπηρεσία μετάφρασης με τεχνητή νοημοσύνη [Co-op Translator](https://github.com/Azure/co-op-translator). Ενώ επιδιώκουμε την ακρίβεια, παρακαλούμε να έχετε υπόψη ότι οι αυτοματοποιημένες μεταφράσεις ενδέχεται να περιέχουν λάθη ή ανακρίβειες. Το πρωτότυπο έγγραφο στη μητρική του γλώσσα πρέπει να θεωρείται η αυθεντική πηγή. Για κρίσιμες πληροφορίες, συνιστάται επαγγελματική ανθρώπινη μετάφραση. Δεν φέρουμε ευθύνη για τυχόν παρεξηγήσεις ή λανθασμένες ερμηνείες που προκύπτουν από τη χρήση αυτής της μετάφρασης.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->