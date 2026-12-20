# Μάθημα 2: Ανάπτυξη πρακτόρων

Στο Μάθημα 1 αντιστοιχίσατε ερωτήσεις κατά την ένταξη νέων εργαζομένων σε εργαλεία. Εδώ θα διαμορφώσετε τον πρώτο τοπικό σας πράκτορα, θα επαληθεύσετε μια απάντηση με βάση τον κατάλογο εργαζομένων και θα δείτε πώς ένας συντονιστής αναθέτει ένα αίτημα σε έναν εξειδικευμένο πράκτορα.

## Εργαλεία και οδηγίες ρύθμισης

### Microsoft Foundry

Τα δείγματα εκτελούνται στη διεργασία Python και χρησιμοποιούν το [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) για συμπερασμό μοντέλου και φιλοξενούμενα εργαλεία. Το άνοιγμα του DevUI τους δεν αναπτύσσει έναν πράκτορα. Η αποστολή μηνυμάτων και η αποθήκευση αρχείων ενδέχεται να επιφέρουν χρεώσεις.

### Μοντέλα OpenAI

Τα δείγματα κώδικα πρακτόρων αυτού του μαθήματος έχουν ρυθμιστεί ώστε να χρησιμοποιούν μοντέλα OpenAI μέσω του [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry).

Ακολουθήστε τις οδηγίες για [Ρύθμιση πόρων Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/tutorials/quickstart-create-foundry-resources) για να αναπτύξετε το `gpt-5.1` για συνομιλία. Για αιτήματα κωδικοποίησης, αναπτύξτε επίσης το `gpt-5-codex` στο ίδιο έργο. Καταγράψτε τα **ονόματα ανάπτυξης**, τα οποία δεν χρειάζεται να είναι τα ονόματα των μοντέλων.

### Microsoft Agent Framework

Όπως αναφέρθηκε νωρίτερα, θα χρησιμοποιήσουμε το [Microsoft Agent Framework](https://github.com/microsoft/agent-framework) τόσο για τη δημιουργία όσο και για τον συντονισμό των πρακτόρων AI.

Από τη ρίζα του αποθετηρίου, δημιουργήστε ένα εικονικό περιβάλλον με **Python 3.12 ή νεότερη έκδοση** και ενεργοποιήστε το. Στη συνέχεια, εγκαταστήστε τα πακέτα του μαθήματος με καθορισμένες εκδόσεις:

```bash
python -m venv .venv
# macOS/Linux: source .venv/bin/activate
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### Έλεγχος ταυτότητας με Azure

Οι πράκτορες πραγματοποιούν έλεγχο ταυτότητας στο Microsoft Foundry χρησιμοποιώντας τα διαπιστευτήρια Azure CLI
(`AzureCliCredential`), επομένως πρέπει να συνδεθείτε πριν εκτελέσετε οποιοδήποτε δείγμα:

```bash
az login
# If you have more than one subscription, select the one with your Foundry project:
az account set --subscription "<your-subscription-id>"
```

Βεβαιωθείτε ότι ο λογαριασμός σας έχει τον ρόλο **Foundry User** στο έργο Foundry, ώστε να μπορεί να δημιουργεί
και να δοκιμάζει πράκτορες. Αυτός ο ρόλος ονομαζόταν παλαιότερα **Azure AI User**; · το αναγνωριστικό του ρόλου και τα βασικά
δικαιώματα [Έλεγχος πρόσβασης βάσει ρόλων του Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)
αν η πύλη εξακολουθεί να εμφανίζει το παλιό όνομα κατά τη σταδιακή μετονομασία.

### Ρύθμιση μεταβλητών .env

Για να εκτελέσετε τα δείγματα κώδικα αυτού του μαθήματος, θα χρειαστεί να δημιουργήσετε ένα `.env` αρχείο 

Για ευκολία, μπορείτε να αντιγράψετε το παρεχόμενο `.env.example` αρχείο:

```bash
cp .env.example .env
``` 

Συμπληρώστε αυτές τις ρυθμίσεις ανάπτυξης:

| Μεταβλητή | Τι είναι | Πού θα τη βρείτε |
|----------|------------|------------------|
| `FOUNDRY_PROJECT_ENDPOINT` | Το έργο **Foundry** τελικό σημείο, που τελειώνει σε `/api/projects/<project>` | Πύλη Foundry → το έργο σας → **Επισκόπηση** → *Τελικά σημεία* |
| `FOUNDRY_MODEL` | Το όνομα ανάπτυξης μοντέλου στο οποίο εκτελούνται οι πράκτορές σας (για παράδειγμα `gpt-5.1`) | Πύλη Foundry → **Μοντέλα + τελικά σημεία** |
| `FOUNDRY_CODING_MODEL` | Ανάπτυξη που χρησιμοποιείται για κωδικοποίηση (η προεπιλεγμένη τιμή είναι `gpt-5-codex`) | Ίδιο έργο → **Μοντέλα + τελικά σημεία** |

### Δημιουργία διανυσματικού χώρου αποθήκευσης εργαζομένων

Ο πράκτορας εργαζομένων, η ροή εργασίας παράδοσης και το Μάθημα 3 αναζητούν σε έναν κατάλογο εργαζομένων που βρίσκεται σε έναν
Microsoft Foundry **διανυσματικό χώρο αποθήκευσης**. Δημιουργήστε τον μία φορά και αντιγράψτε το αναγνωριστικό που εμφανίζει στο `.env`
ως `VECTOR_STORE_ID` (εκτελείται από τη ρίζα του αποθετηρίου, ώστε να εντοπίσει το `.env`):

```bash
python setup_vector_store.py
```

Και τα δύο σημεία εισόδου ρύθμισης ανεβάζουν το ίδιο [`data/employees.md`](../data/employees.md) σε νέο χώρο αποθήκευσης· εκτελέστε μόνο ένα. Αν χρησιμοποιείτε δικό σας λογαριασμό αποθήκευσης, ελέγξτε τα [δικαιώματα αναζήτησης αρχείων](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/file-search#prerequisites), συμπεριλαμβανομένου του **Storage Blob Data Contributor** για τις μεταφορτώσεις.

### Εκτέλεση δείγματος

Κάθε πράκτορας εκτελεί το δικό του τοπικό DevUI. Για παράδειγμα:

```bash
python lesson-2-agent-development/employee-search-agent.py
```

Ανοίξτε το `http://localhost:8090`. Αν το DevUI ζητήσει διακριτικό bearer, επικολλήστε το **τοπικό διακριτικό DevUI** από το τερματικό, όχι τα διαπιστευτήρια Azure ή GitHub. Δοκιμάστε «Ποιος είναι ο διευθυντής της ομάδας AI Engineering;» και επαληθεύστε την απάντηση με βάση [`data/employees.md`](../data/employees.md). Διακόψτε τον διακομιστή με Ctrl+C. Χρησιμοποιήστε ξανά τον διανυσματικό χώρο αποθήκευσης για το Μάθημα 3· αφαιρέστε τον και το αρχείο που μεταφορτώθηκε από το έργο όταν ολοκληρώσετε το μάθημα.

## Οι πράκτορες αυτού του μαθήματος

Κάθε δείγμα είναι ένας αυτόνομος πράκτορας που έχει δημιουργηθεί με το Microsoft Agent Framework. Μαζί
υλοποιούν τα σενάρια που σχεδιάσατε στο [Μάθημα 1](../lesson-1-agent-design/README.md):

| Δείγμα | Σενάριο μαθήματος 1 | Εργαλείο που χρησιμοποιείται | Θύρα |
|--------|-------------------|-----------|------|
| `employee-search-agent.py` | Σενάριο 1 — Αναζήτηση εργαζομένων | Φιλοξενούμενη στο Foundry **αναζήτηση αρχείων** σε διανυσματικό χώρο αποθήκευσης | 8090 |
| `task-recommendation-agent.py` | Σενάριο 2 — Πρόταση εργασιών | **GitHub MCP** διακομιστής (φιλοξενούμενο εργαλείο MCP) | 8095 |
| `azure-learning-agent.py` | Σενάριο 3 — Βοηθός κώδικα (έρευνα) | **Microsoft Learn MCP** διακομιστής (φιλοξενούμενο εργαλείο MCP) | 8092 |
| `coding-agent.py` | Σενάριο 3 — Βοηθός κώδικα (κώδικας) | Απευθείας μοντέλο κωδικοποίησης· χωρίς εργαλείο Code Interpreter | 8093 |
| `learning-recommendation-agent.py` | Υποστηρικτικός πράκτορας | Learn MCP + συλλογισμός | 8091 |
| `agent-orchestration.py` | Δρομολογεί ερωτήσεις σχετικά με ανθρώπους, μάθηση και κώδικα (δεν καλεί το GitHub) | Πολλαπλών πρακτόρων **παράδοση** συντονισμός | 8094 |

Για να δοκιμάσετε μια παράδοση, εκκινήστε το `python lesson-2-agent-development/agent-orchestration.py` και ανοίξτε τη θύρα 8094. Ρωτήστε «Δείξε μου ένα παράδειγμα Python για μια συνάρτηση Azure που ενεργοποιείται μέσω HTTP». Ελέγξτε αν γίνεται πρώτα παράδοση στον πράκτορα μάθησης για την τεκμηρίωση και έπειτα στον πράκτορα κωδικοποίησης για ένα απόσπασμα. Εξετάστε τον κώδικα που δημιουργήθηκε πριν τον εκτελέσετε.

> **Σημείωση σχετικά με τον πράκτορα προτάσεων εργασιών.** `task-recommendation-agent.py` χρειάζεται ένα
> `GITHUB_PERSONAL_ACCESS_TOKEN` στο `.env` (δημιουργήστε ένα στο
> <https://github.com/settings/personal-access-tokens/new>). Διαβάζει τα πρόσφατα
> commit στο GitHub και τα ανοιχτά issues στο αποθετήριο που καθορίζετε. Χρησιμοποιήστε ένα βραχύβιο διακριτικό λεπτομερούς πρόσβασης
> με πρόσβαση μόνο για ανάγνωση στα **Contents** και **Issues** μόνο στα επιθυμητά αποθετήρια.
> Ο πράκτορας προωθεί το διακριτικό μέσω Foundry στο GitHub. Μην το επικολλήσετε στο DevUI.

Για να συγκρίνετε αυτούς τους πράκτορες εντός διεργασίας με έναν πόρο με εκδόσεις στο Foundry, συνεχίστε στα παραδείγματα για [αποθηκευμένους πράκτορες prompt και harness Microsoft Copilot](./saved-agents/README.md). Για να επιτρέψετε σε έναν χρήστη να μιλήσει σε έναν πράκτορα αντί να πληκτρολογεί, δείτε το [Μάθημα 11: φωνητικοί πράκτορες](../lesson-11-voice-agents/README.md).

## Πόροι

- [Επισκόπηση Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Πράκτορες prompt στο Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Χρήση του Microsoft Copilot harness με πράκτορες prompt (προεπισκόπηση)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Ανακοίνωση Microsoft Copilot harness και ανθεκτικότητα φιλοξενούμενων πρακτόρων](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Πράκτορες που υποστηρίζονται από το Microsoft Copilot harness στο Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Σύγκριση δηλωτικών πρακτόρων και πρακτόρων προσαρμοσμένης μηχανής για το Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Ενσωμάτωση του Microsoft Agent Framework με το Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Έλεγχος πρόσβασης βάσει ρόλων στο Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Αποποίηση ευθυνών**:
Αυτό το έγγραφο έχει μεταφραστεί χρησιμοποιώντας την υπηρεσία μετάφρασης με τεχνητή νοημοσύνη [Co-op Translator](https://github.com/Azure/co-op-translator). Ενώ επιδιώκουμε την ακρίβεια, παρακαλούμε να έχετε υπόψη ότι οι αυτοματοποιημένες μεταφράσεις ενδέχεται να περιέχουν λάθη ή ανακρίβειες. Το πρωτότυπο έγγραφο στη μητρική του γλώσσα πρέπει να θεωρείται η αυθεντική πηγή. Για κρίσιμες πληροφορίες, συνιστάται επαγγελματική ανθρώπινη μετάφραση. Δεν φέρουμε ευθύνη για τυχόν παρεξηγήσεις ή λανθασμένες ερμηνείες που προκύπτουν από τη χρήση αυτής της μετάφρασης.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->