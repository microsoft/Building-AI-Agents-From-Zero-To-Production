# Μάθημα 2 Ανάπτυξη Πρακτόρων

Στο Μάθημα 1 αντιστοιχίσατε ερωτήσεις ένταξης στο δυναμικό με εργαλεία. Εδώ θα διαμορφώσετε τον πρώτο σας τοπικό agent, θα επαληθεύσετε μια απάντηση με βάση τον κατάλογο εργαζομένων και θα δείτε πώς ένας συντονιστής αναθέτει ένα αίτημα σε έναν ειδικό.

## Εργαλεία και Οδηγίες Ρύθμισης

### Microsoft Foundry

Τα δείγματα εκτελούνται στη διεργασία Python σας και χρησιμοποιούν [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) για την εκτέλεση συμπερασμάτων από μοντέλα και τη χρήση φιλοξενούμενων εργαλείων. Το άνοιγμα του DevUI τους δεν αναπτύσσει έναν agent. Η αποστολή μηνυμάτων και η αποθήκευση αρχείων ενδέχεται να επιφέρουν χρεώσεις.

### Μοντέλα OpenAI

Τα δείγματα κώδικα agent σε αυτό το μάθημα έχουν ρυθμιστεί ώστε να χρησιμοποιούν μοντέλα OpenAI μέσω [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry).

Ακολουθήστε [Ρυθμίστε τους πόρους του Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/tutorials/quickstart-create-foundry-resources) για να αναπτύξετε `gpt-5.1` για συνομιλία. Για αιτήματα προγραμματισμού, αναπτύξτε επίσης `gpt-5-codex` στο ίδιο έργο. Καταγράψτε τα **ονόματα των αναπτύξεων**, , τα οποία δεν χρειάζεται να είναι τα ονόματα των μοντέλων.

### Microsoft Agent Framework

Όπως αναφέρθηκε προηγουμένως, θα χρησιμοποιήσουμε το [Microsoft Agent Framework](https://github.com/microsoft/agent-framework) για να δημιουργήσουμε και να οργανώσουμε τους Πράκτορες AI μας.

Από τη ρίζα του αποθετηρίου, δημιουργήστε ένα εικονικό περιβάλλον με **Python 3.12 ή νεότερη έκδοση** και ενεργοποιήστε το. Στη συνέχεια, εγκαταστήστε τα πακέτα του μαθήματος με κλειδωμένες εκδόσεις:

```bash
python -m venv .venv
# macOS/Linux: source .venv/bin/activate
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### Πιστοποίηση με το Azure

Οι πράκτορες πιστοποιούνται στο Microsoft Foundry χρησιμοποιώντας τα διαπιστευτήρια Azure CLI σας
(`AzureCliCredential`), οπότε πρέπει να συνδεθείτε πριν εκτελέσετε οποιοδήποτε δείγμα:

```bash
az login
# Εάν έχετε περισσότερες από μία συνδρομές, επιλέξτε αυτή με το έργο Foundry σας:
az account set --subscription "<your-subscription-id>"
```

Βεβαιωθείτε ότι ο λογαριασμός σας διαθέτει τον **Foundry User** ρόλο στο έργο Foundry, ώστε να μπορεί να δημιουργεί
και να δοκιμάζει πράκτορες. Αυτός ο ρόλος ονομαζόταν προηγουμένως **Azure AI User**; · το αναγνωριστικό του ρόλου και οι βασικές
άδειές του παραμένουν αμετάβλητες. Ανατρέξτε στον [Έλεγχο πρόσβασης βάσει ρόλων του Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)
αν η πύλη εξακολουθεί να εμφανίζει το παλιό όνομα κατά τη σταδιακή διάθεση της μετονομασίας.

### Ρύθμιση μεταβλητών .env

Για να εκτελέσετε τα παραδείγματα κώδικα σε αυτό το μάθημα, θα χρειαστεί να δημιουργήσετε ένα αρχείο `.env` στον ριζικό φάκελο αυτού του έργου. 

Για να γίνει πιο εύκολο, μπορείτε να αντιγράψετε το παρεχόμενο αρχείο `.env.example`:

```bash
cp .env.example .env
``` 

Συμπληρώστε αυτές τις ρυθμίσεις ανάπτυξης:

| Μεταβλητή | Τι είναι | Πού θα το βρείτε |
|----------|------------|------------------|
| `FOUNDRY_PROJECT_ENDPOINT` | Το Foundry σας **έργο** τελικό σημείο, που τελειώνει σε `/api/projects/<project>` | Πύλη Foundry → το έργο σας → **Επισκόπηση** → *Τελικά σημεία* |
| `FOUNDRY_MODEL` | Το όνομα της ανάπτυξης μοντέλου στην οποία εκτελούνται οι πράκτορές σας (για παράδειγμα `gpt-5.1`) | Πύλη Foundry → **Μοντέλα + τελικά σημεία** |
| `FOUNDRY_CODING_MODEL` | Ανάπτυξη που χρησιμοποιείται για προγραμματισμό (από προεπιλογή είναι `gpt-5-codex`) | Το ίδιο έργο → **Μοντέλα + τελικά σημεία** |

### Δημιουργήστε το vector store των υπαλλήλων

Ο πράκτορας εργαζομένου, η ροή εργασίας παράδοσης και το Μάθημα 3 αναζητούν έναν κατάλογο εργαζομένων που βρίσκεται σε ένα
Microsoft Foundry **διανυσματικό αποθετήριο**. Δημιουργήστε το μία φορά και αντιγράψτε το αναγνωριστικό που εμφανίζει στο `.env`
ως `VECTOR_STORE_ID` (εκτελέστε το από τη ρίζα του αποθετηρίου, ώστε να εντοπίσει το `.env`):

```bash
python setup_vector_store.py
```

Και τα δύο σημεία εισόδου ρύθμισης ανεβάζουν το ίδιο [`data/employees.md`](../data/employees.md) σε ένα νέο χώρο αποθήκευσης· εκτελέστε μόνο ένα. Αν χρησιμοποιείτε τον δικό σας λογαριασμό αποθήκευσης, ελέγξτε τα [δικαιώματα αναζήτησης αρχείων](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/file-search#prerequisites), συμπεριλαμβανομένου του **Storage Blob Data Contributor** για τις μεταφορτώσεις.

### Εκτέλεση ενός δείγματος

Κάθε πράκτορας τρέχει το δικό του τοπικό DevUI. Για παράδειγμα:

```bash
python lesson-2-agent-development/employee-search-agent.py
```

Ανοίξτε `http://localhost:8090`. Αν το DevUI σάς ζητήσει διακριτικό bearer, επικολλήστε **το τοπικό διακριτικό του DevUI** από το τερματικό, όχι τα διαπιστευτήρια Azure ή GitHub. Δοκιμάστε «Ποιος διαχειρίζεται την ομάδα AI Engineering;» και ελέγξτε την απάντηση συγκρίνοντάς την με [`data/employees.md`](../data/employees.md). Διακόψτε τον διακομιστή με Ctrl+C. Επαναχρησιμοποιήστε το διανυσματικό αποθετήριο για το Μάθημα 3· αφαιρέστε το και το μεταφορτωμένο αρχείο από το έργο όταν ολοκληρώσετε το μάθημα.

## Οι πράκτορες αυτού του μαθήματος

Κάθε δείγμα είναι ένας αυτόνομος πράκτορας που έχει δημιουργηθεί με το Microsoft Agent Framework. Μαζί 
υλοποιούν τα σενάρια που σχεδιάσατε στο [Μάθημα 1](../lesson-1-agent-design/README.md):

| Δείγμα | Σενάριο μαθήματος 1 | Εργαλείο που χρησιμοποιήθηκε | Θύρα |
|--------|-------------------|-----------|------|
| `employee-search-agent.py` | Σενάριο 1 — Αναζήτηση εργαζομένων | φιλοξενούμενη στο Foundry **αναζήτηση αρχείων** σε διανυσματικό χώρο αποθήκευσης | 8090 |
| `task-recommendation-agent.py` | Σενάριο 2 — Σύσταση εργασιών | **GitHub MCP** διακομιστής (φιλοξενούμενο εργαλείο MCP) | 8095 |
| `azure-learning-agent.py` | Σενάριο 3 — Βοηθός κώδικα (έρευνας) | **Microsoft Learn MCP** διακομιστής (φιλοξενούμενο εργαλείο MCP) | 8092 |
| `coding-agent.py` | Σενάριο 3 — Βοηθός κώδικα (κώδικα) | Μοντέλο προγραμματισμού απευθείας· χωρίς εργαλείο Code Interpreter | 8093 |
| `learning-recommendation-agent.py` | Βοηθητικός πράκτορας | Learn MCP + συλλογισμός | 8091 |
| `agent-orchestration.py` | Δρομολογεί ερωτήματα σχετικά με ανθρώπους, μάθηση και προγραμματισμό (δεν καλεί το GitHub) | πολλαπλών πρακτόρων **παράδοση** ενορχήστρωση | 8094 |

Για να δοκιμάσετε μια μεταβίβαση, ξεκινήστε `python lesson-2-agent-development/agent-orchestration.py` και ανοίξτε τη θύρα 8094. Ζητήστε «Δείξε μου ένα παράδειγμα Python μιας Azure Function που ενεργοποιείται μέσω HTTP». Παρατηρήστε τη διαλογή να παραπέμπει στον εκπαιδευτικό agent για τεκμηρίωση και έπειτα στον agent κωδικοποίησης για ένα απόσπασμα κώδικα. Ελέγξτε τον παραγόμενο κώδικα προτού τον εκτελέσετε μόνοι σας.

> **Σημείωση σχετικά με τον Πράκτορα Προτάσεων Εργασιών.** `task-recommendation-agent.py` χρειάζεται ένα
> `GITHUB_PERSONAL_ACCESS_TOKEN` στο `.env` (δημιουργήστε ένα στη διεύθυνση
> <https://github.com/settings/personal-access-tokens/new>). Διαβάζει τις πρόσφατες
> δεσμεύσεις GitHub και ανοιχτά ζητήματα στο αποθετήριο που καθορίζετε. Χρησιμοποιήστε ένα λεπτομερούς εμβέλειας και βραχύβιο
> διακριτικό με δικαιώματα μόνο για ανάγνωση στα **Contents** και **Issues** των επιθυμητών αποθετηρίων.
> Ο πράκτορας προωθεί το διακριτικό μέσω του Foundry στο GitHub. Μην το επικολλήσετε στο DevUI.

Για να συγκρίνετε αυτούς τους πράκτορες που εκτελούνται εντός της διεργασίας με έναν πόρο με εκδόσεις στο Foundry, συνεχίστε στα [παραδείγματα πράκτορα με αποθηκευμένη προτροπή και περιβάλλοντος δοκιμών του Microsoft Copilot](./saved-agents/README.md). Για να επιτρέψετε σε έναν χρήστη να συνομιλήσει με έναν πράκτορα αντί να πληκτρολογεί, δείτε [Μάθημα 11: φωνητικοί πράκτορες](../lesson-11-voice-agents/README.md).

## Πόροι

- [Επισκόπηση του Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Agents προτροπών στο Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Χρήση του Microsoft Copilot harness με agents προτροπών (προεπισκόπηση)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Ανακοίνωση του Microsoft Copilot harness και ανθεκτικότητα φιλοξενούμενων agents](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agents με την υποστήριξη του Microsoft Copilot harness στο Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Σύγκριση δηλωτικών agents και agents προσαρμοσμένης μηχανής για το Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Ενσωμάτωση του Microsoft Agent Framework με το Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Έλεγχος πρόσβασης βάσει ρόλων στο Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Αποποίηση ευθυνών**:
Αυτό το έγγραφο έχει μεταφραστεί χρησιμοποιώντας την υπηρεσία μετάφρασης με τεχνητή νοημοσύνη [Co-op Translator](https://github.com/Azure/co-op-translator). Ενώ επιδιώκουμε την ακρίβεια, παρακαλούμε να έχετε υπόψη ότι οι αυτοματοποιημένες μεταφράσεις ενδέχεται να περιέχουν λάθη ή ανακρίβειες. Το πρωτότυπο έγγραφο στη μητρική του γλώσσα πρέπει να θεωρείται η αυθεντική πηγή. Για κρίσιμες πληροφορίες, συνιστάται επαγγελματική ανθρώπινη μετάφραση. Δεν φέρουμε ευθύνη για τυχόν παρεξηγήσεις ή λανθασμένες ερμηνείες που προκύπτουν από τη χρήση αυτής της μετάφρασης.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->