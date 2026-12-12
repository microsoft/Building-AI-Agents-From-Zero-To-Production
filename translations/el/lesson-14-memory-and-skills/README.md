# Μάθημα 14: Μακροπρόθεσμη μνήμη και επαναχρησιμοποιήσιμες δεξιότητες για agents του Foundry (προεπισκόπηση)

> **Κατάσταση: προεπισκόπηση. Ελέγχθηκε στις 10 Δεκεμβρίου 2026.** Οι χώροι αποθήκευσης μνήμης, το εργαλείο αναζήτησης μνήμης, οι δεξιότητες του Foundry
> και το περιβάλλον Microsoft Copilot είναι όλα δυνατότητες προεπισκόπησης. Τα ονόματα, τα όρια και οι περιοχές μπορούν να
> αλλάξουν. Δείτε τους [Συμπληρωματικούς όρους χρήσης για τις προεπισκοπήσεις του Microsoft Azure](https://azure.microsoft.com/support/legal/preview-supplemental-terms/).

## Τι θα μάθετε

- Πώς ένα **κατάστημα μνήμης** διατηρεί πληροφορίες για έναν χρήστη μεταξύ συνομιλιών και σε τι διαφέρει αυτό από την
  αποθήκευση συνομιλιών στο [Μάθημα 5](../lesson-5-hosted-agents-production/README.md).
- Πώς να ορίσετε το εύρος της μνήμης ανά χρήστη, να την προσαρτήσετε σε έναν agent με το εργαλείο αναζήτησης μνήμης και να διαγράψετε τις
  μνήμες ενός χρήστη.
- Πώς να δημιουργήσετε μια **δεξιότητα** (ένα πακέτο με εκδόσεις `SKILL.md` πακέτο), να δημοσιεύσετε την έκδοση 2 και να προσαρτήσετε μια καρφιτσωμένη
  έκδοση σε έναν agent.
- Πώς διαφέρουν οι δεξιότητες από τα εργαλεία και τους διακομιστές MCP που διαχειριστήκατε στο [Μάθημα 6](../lesson-6-toolbox/README.md).

## Προαπαιτούμενα

| Απαίτηση | Λεπτομέρειες |
|------|--------|
| Έργο Foundry | Έργο Microsoft Foundry σε περιοχή που υποστηρίζει μνήμη (και το περιβάλλον Copilot για το βήμα προσάρτησης δεξιότητας). Ελέγξτε τις σελίδες Learn στις [Πηγές](#sources). |
| Ρόλος | Foundry User στο έργο |
| Μοντέλο συνομιλίας | Μια `gpt-5.1` ανάπτυξη (`FOUNDRY_MODEL`) |
| Μοντέλο ενσωμάτωσης | Μια ανάπτυξη ενσωμάτωσης στο ίδιο έργο (`MEMORY_EMBEDDING_MODEL`). Το παράδειγμα του Learn χρησιμοποιεί `text-embedding-3-small`. Ελέγξτε το χρονοδιάγραμμα απόσυρσης μοντέλων πριν επιλέξετε. |
| Εργαλεία | Python 3.12+, συνδεδεμένο Azure CLI (`az login`), `azd` 1.40.2 ή νεότερη έκδοση με την επέκταση `azure.ai.skills` 1.0.1 |
| Πακέτα | `pip install -r requirements.txt` (χρησιμοποιεί `azure-ai-projects` 2.11.0) |
| Κόστος | Η ανάπτυξη ενσωμάτωσης, οι κλήσεις μοντέλου και η εξαγωγή μνήμης χρεώνονται. Διατηρήστε μικρή χωρητικότητα και καθαρίστε τα πάντα στο τέλος. |

## 1. Έννοιες

### Μνήμη έναντι ιστορικού συνομιλιών

| | Αποθήκευση συνομιλιών (Μάθημα 5) | Κατάστημα μνήμης (αυτό το μάθημα, προεπισκόπηση) | Ιστορικό που αποθηκεύετε εσείς |
|---|---|---|---|
| Περιέχει | Κάθε σειρά μηνυμάτων μιας συνομιλίας | Συμπυκνωμένα γεγονότα για τον χρήστη, περιλήψεις και οδηγίες που έχουν διδαχθεί | Ό,τι σχεδιάσετε |
| Διάρκεια ζωής | Μία συνομιλία | Μεταξύ συνομιλιών, με κλειδί ένα `scope` | Μέχρι να το διαγράψετε |
| Εξαγωγή | Καμία (επανάληψη) | Γίνεται αυτόματα από μοντέλο συνομιλίας και έπειτα ενσωματώνεται για αναζήτηση | Το γράφετε εσείς |
| Απαιτεί | Αναγνωριστικό συνομιλίας | Μοντέλο συνομιλίας, μοντέλο ενσωμάτωσης, εύρος ανά χρήστη | Βάση δεδομένων και κώδικα ανάκτησης |
| Διαγραφή | Διαγράψτε τη συνομιλία | `delete_scope` για έναν χρήστη ή διαγράψτε το κατάστημα | Ο κώδικάς σας |

Χρησιμοποιήστε τη μνήμη για γεγονότα που ο agent *έμαθε* για ένα άτομο. Χρησιμοποιήστε το Foundry IQ ή το AI Search για επιμελημένη
εταιρική γνώση και την αναζήτηση αρχείων για τα έγγραφα του ίδιου του χρήστη.

### Δεξιότητες έναντι εργαλείων έναντι MCP

| | Εργαλείο ή διακομιστής MCP ([Μάθημα 6](../lesson-6-toolbox/README.md)) | Δεξιότητα (αυτό το μάθημα, προεπισκόπηση) |
|---|---|---|
| Τι είναι | Ένα καλούμενο τελικό σημείο που *εκτελεί* κάτι | Ένας φάκελος με ένα `SKILL.md` που λέει στο μοντέλο *πώς* να εκτελέσει κάτι |
| Διαχείριση εκδόσεων | Εκδόσεις εργαλειοθήκης | Αμετάβλητες εκδόσεις δεξιοτήτων και ένα προεπιλεγμένο στοιχείο που μπορεί να αλλάξει |
| Εκτελεί κώδικα | Ναι, στον διακομιστή | Όχι, είναι οδηγίες (και προαιρετικά αρχεία αναφοράς) |

Μια δεξιότητα μπορεί να καρφιτσωθεί σε έναν agent προτροπών που χρησιμοποιεί το περιβάλλον Microsoft Copilot (προεπισκόπηση), να προσαρτηθεί σε
μια εργαλειοθήκη ή να ληφθεί σε ένα έργο agent.

## 2. Μνήμη

### Δημιουργήστε την ανάπτυξη ενσωμάτωσης

Ένα κατάστημα μνήμης χρειάζεται μια ανάπτυξη ενσωμάτωσης. Δημιουργήστε μία στον λογαριασμό σας Foundry (οι αναπτύξεις βρίσκονται στον
λογαριασμό και όχι στη συνδρομή). Η χωρητικότητα 1 αρκεί για αυτό το μάθημα. Αν `Standard` δεν προσφέρεται
στην περιοχή σας, χρησιμοποιήστε `GlobalStandard`.

**PowerShell**

```powershell
az cognitiveservices account deployment create `
  --resource-group $env:AZURE_RESOURCE_GROUP --name $env:AZURE_AI_ACCOUNT_NAME `
  --deployment-name lesson14-embedding --model-name text-embedding-3-small `
  --model-version 1 --model-format OpenAI --sku-name GlobalStandard --sku-capacity 1
```

**bash**

```bash
az cognitiveservices account deployment create \
  --resource-group "$AZURE_RESOURCE_GROUP" --name "$AZURE_AI_ACCOUNT_NAME" \
  --deployment-name lesson14-embedding --model-name text-embedding-3-small \
  --model-version 1 --model-format OpenAI --sku-name GlobalStandard --sku-capacity 1
```

### Ορίστε το περιβάλλον

Αντιγράψτε `.env.example`, συμπληρώστε τα στοιχεία και εξαγάγετέ τα. Παράδειγμα για μία περίοδο λειτουργίας:

**PowerShell**

```powershell
$env:FOUNDRY_PROJECT_ENDPOINT = "<project-endpoint>"
$env:FOUNDRY_MODEL = "gpt-5.1"
$env:MEMORY_EMBEDDING_MODEL = "lesson14-embedding"
$env:MEMORY_STORE_NAME = "lesson14-memory"
$env:MEMORY_AGENT_NAME = "lesson14-memory-agent"
```

**bash**

```bash
export FOUNDRY_PROJECT_ENDPOINT="<project-endpoint>"
export FOUNDRY_MODEL="gpt-5.1"
export MEMORY_EMBEDDING_MODEL="lesson14-embedding"
export MEMORY_STORE_NAME="lesson14-memory"
export MEMORY_AGENT_NAME="lesson14-memory-agent"
```

### Δημιουργήστε το κατάστημα και τον agent και, στη συνέχεια, εκτελέστε την επίδειξη

```text
python memory_agent.py setup
python memory_agent.py demo
```

`setup` δημιουργεί το κατάστημα μνήμης (`MemoryStoreDefaultDefinition` με τα μοντέλα συνομιλίας και ενσωμάτωσης που χρησιμοποιείτε,
με ενεργοποιημένη τη δημιουργία προφίλ χρήστη και σύνοψης συνομιλίας) και έναν agent προτροπών με `MemorySearchPreviewTool`. Το
εύρος του εργαλείου είναι `{{$userId}}`, το οποίο συμπληρώνει το Foundry από την `x-memory-user-id` κεφαλίδα που στέλνετε σε κάθε κλήση.

`demo` εκτελεί τρεις συνομιλίες:

1. Η Alice λέει ότι είναι χορτοφάγος, της αρέσει ο σκούρος καβουρδισμένος καφές και εργάζεται με Python.
2. Το σκριπτ περιμένει **μία φορά** (προεπιλογή 70 s) επειδή η εξαγωγή είναι ασύγχρονη και γίνεται με καθυστέρηση αποσφαλμάτωσης από το
   `update_delay`.
3. Μια εντελώς νέα συνομιλία για την Alice ρωτά τι να παραγγείλει. Ο agent θυμάται τα στοιχεία της.
4. Μια νέα συνομιλία για τον Bob κάνει την ίδια ερώτηση. Ο agent δεν γνωρίζει τίποτα γι' αυτόν.

Παρατηρημένο αποτέλεσμα (συντομευμένο):

```text
Session 2 (alice, new conversation):
For you, I'd order a dark roast coffee ... Since you're vegetarian ...
Session 3 (bob, new conversation):
I don't actually know anything about your diet yet ...
```

### Επιθεώρηση και διαγραφή των μνημών ενός χρήστη

```text
python memory_agent.py show alice
python memory_agent.py forget alice
python memory_agent.py show alice
```

```text
5 memories for alice
Deleted all memories for alice
0 memories for alice
```

Τα πέντε στοιχεία περιλάμβαναν στοιχεία προφίλ, μια σύνοψη συνομιλίας και δύο *διαδικαστικά* στοιχεία (οδηγίες που
έμαθε). Η διαδικαστική μνήμη είναι ενεργοποιημένη από προεπιλογή, επομένως αναμένετε περισσότερα από τα γεγονότα που πληκτρολογήσατε.

### Απόρρητο και ασφάλεια

- Τα καταστήματα μνήμης περιέχουν προσωπικά δεδομένα. Ενημερώστε τους χρήστες για το τι διατηρείται και δώστε τους τη δυνατότητα να το διαγράψουν
  (`delete_scope` ανά χρήστη· η διαγραφή του καταστήματος είναι μη αναστρέψιμη).
- Χρησιμοποιήστε `user_profile_details` για να εξαιρέσετε ευαίσθητα δεδομένα και `default_ttl_seconds` (που ορίζεται κατά τη δημιουργία)
  για αυτόματη λήξη.
- Η μνήμη μπορεί να δηλητηριαστεί μέσω έγχυσης προτροπών. Χρησιμοποιήστε το Content Safety και δοκιμάστε επιθέσεις.
- Όρια: 100 πεδία εμβέλειας ανά κατάστημα και 10.000 μνήμες ανά πεδίο εμβέλειας. Δεν υποστηρίζεται με VNet.

## 3. Δεξιότητες

Οι δύο εκδόσεις δεξιοτήτων σε αυτόν τον φάκελο είναι `skills/dev-onboarding/v1` και `v2`. Η έκδοση 2 προσθέτει ένα
υποχρεωτικό βήμα εκπαίδευσης ασφάλειας. Κάθε φάκελος έχει ένα `SKILL.md` με `name` και `description` μεταδεδομένα
κεφαλίδας (και τα δύο χωρίς εισαγωγικά· το όνομα αποτελείται από πεζά γράμματα, ψηφία και παύλες, έως 64 χαρακτήρες).

### Με το azd

Η ομάδα εντολών είναι `azd ai skill` (στον ενικό). Τα μεταδεδομένα κεφαλίδας `name` πρέπει να είναι ίδια με το όνομα της δεξιότητας,
οπότε χρησιμοποιήστε ένα αντίγραφο του φακέλου του οποίου το `name` αντιστοιχεί στη δεξιότητα που δημιουργείτε.

**PowerShell**

```powershell
azd ai skill create dev-onboarding --file .\skills\dev-onboarding\v1 --no-prompt
azd ai skill update dev-onboarding --file .\skills\dev-onboarding\v2 --no-prompt
azd ai skill list -o table --no-prompt
azd ai skill show dev-onboarding --no-prompt
azd ai skill update dev-onboarding --set-default-version 1 --no-prompt
azd ai skill download dev-onboarding --version 2 --output-dir .\downloaded --no-prompt
azd ai skill delete dev-onboarding --force --no-prompt
```

**bash**

```bash
azd ai skill create dev-onboarding --file ./skills/dev-onboarding/v1 --no-prompt
azd ai skill update dev-onboarding --file ./skills/dev-onboarding/v2 --no-prompt
azd ai skill list -o table --no-prompt
azd ai skill show dev-onboarding --no-prompt
azd ai skill update dev-onboarding --set-default-version 1 --no-prompt
azd ai skill download dev-onboarding --version 2 --output-dir ./downloaded --no-prompt
azd ai skill delete dev-onboarding --force --no-prompt
```

`update` δεν αλλάζει ποτέ μια υπάρχουσα έκδοση· δημιουργεί την επόμενη. `--set-default-version` μετακινεί την
προεπιλεγμένη έκδοση για επαναφορά.

### Με το SDK

`manage_skill.py` χρησιμοποιεί `project.beta.skills`. Συμπιέζει τον φάκελο (με `SKILL.md` στη
ρίζα του αρχείου), ελέγχει το όνομα και τον μεταφορτώνει.

```text
python manage_skill.py create dev-onboarding skills/dev-onboarding/v1
python manage_skill.py version dev-onboarding skills/dev-onboarding/v2
python manage_skill.py versions dev-onboarding
python manage_skill.py default dev-onboarding 1
python manage_skill.py list
```

```text
uploaded version 1, default version 1
uploaded version 2, default version 2
default version is now 1
dev-onboarding  default=1  latest=2
```

Η μεταφόρτωση μιας έκδοσης την όρισε επίσης ως προεπιλεγμένη, επομένως εκτελέστε `default` όταν θέλετε να επαναφέρετε προηγούμενη έκδοση.

### Προσαρτήστε σε έναν agent και υποβάλετε ερώτηση

Η προσάρτηση απαιτεί περιοχή και έργο που υποστηρίζουν το περιβάλλον Microsoft Copilot (προεπισκόπηση). Καρφιτσώστε μια
έκδοση ώστε ο agent να μην αλλάξει όταν αλλάξει η προεπιλεγμένη:

```text
python manage_skill.py attach dev-onboarding 2 --agent-name lesson14-skill-agent
python manage_skill.py ask lesson14-skill-agent "I start on the team Monday. What should I do on day one?"
```

Η απάντηση ακολούθησε τη λίστα ελέγχου της δεξιότητας, συμπεριλαμβανομένου του βήματος ασφάλειας της έκδοσης 2. Οι agents του περιβάλλοντος είναι
προσβάσιμοι μόνο μέσω του δικού τους τελικού σημείου agent και χρειάζονται συνομιλία σε κάθε κλήση, την οποία
`ask` διαχειρίζεται.

## 4. Εκκαθάριση

```text
python memory_agent.py forget alice
python memory_agent.py cleanup
python manage_skill.py delete dev-onboarding
```

Διαγράψτε τον agent δεξιότητας με το API agents (`force`), έπειτα διαγράψτε την ανάπτυξη ενσωμάτωσης:

**PowerShell**

```powershell
az cognitiveservices account deployment delete `
  --resource-group $env:AZURE_RESOURCE_GROUP --name $env:AZURE_AI_ACCOUNT_NAME `
  --deployment-name lesson14-embedding
```

**bash**

```bash
az cognitiveservices account deployment delete \
  --resource-group "$AZURE_RESOURCE_GROUP" --name "$AZURE_AI_ACCOUNT_NAME" \
  --deployment-name lesson14-embedding
```

## Αντιμετώπιση προβλημάτων

| Σύμπτωμα | Επίλυση |
|---------|-----|
| `SKU 'Standard' ... not supported in this region` | Χρησιμοποιήστε `--sku-name GlobalStandard`. |
| Η δεύτερη συνεδρία της Alice δεν ανακαλεί | Η εξαγωγή είναι ασύγχρονη. Περιμένετε περισσότερο από `MEMORY_UPDATE_DELAY`ή αυξήστε το `MEMORY_WAIT_SECONDS`. |
| `azd ai skill` αποτυγχάνει με σφάλμα ελέγχου ταυτότητας | Το azd διατηρεί τη δική του σύνδεση: εκτελέστε `azd auth login`. Το σκριπτ SDK χρησιμοποιεί `az login`. |
| `Managed harness agents can only be called through the agent endpoint route` | Χρησιμοποιήστε `get_openai_client(agent_name=...)` ως `manage_skill.py ask` επίσης. |
| `conversation parameter is required` | Δημιουργήστε πρώτα μια συνομιλία και μεταβιβάστε το αναγνωριστικό της. |
| Η μεταφόρτωση δεξιότητας απορρίφθηκε | Χωρίς εισαγωγικά `name` και `description`, το όνομα να είναι ίδιο με το όνομα της δεξιότητας, έως 512 αρχεία. |

## Τι επαληθεύτηκε

**Ζωντανή (10 Δεκεμβρίου 2026, προσωρινό έργο, Βόρειες Κεντρικές ΗΠΑ):** δημιουργία της ανάπτυξης ενσωμάτωσης,
του καταστήματος μνήμης και του agent· ανάκληση μεταξύ συνομιλιών για έναν χρήστη και απομόνωση για άλλον·
`search_memories`, `delete_scope`, διαγραφή καταστήματος και agent· δημιουργία δεξιότητας με SDK, δεύτερη έκδοση, καταχώριση
εκδόσεων, αλλαγή προεπιλογής, προσάρτηση σε agent περιβάλλοντος Copilot, μία `ask`, και διαγραφή ανάπτυξης
.

**Δεν επαληθεύτηκε ζωντανά:** οι `azd ai skill` εντολές (ο έλεγχος ταυτότητας azd απέτυχε στο δοκιμαστικό
περιβάλλον, επομένως ελέγχθηκαν εκτός σύνδεσης μόνο με βάση τη βοήθεια του CLI), `azd ai skill download`, καθώς και η
προσάρτηση δεξιότητας σε εργαλειοθήκη.

**Εκτός σύνδεσης:** `tests/test_memory_and_skills.py` ελέγχει τα μεταδεδομένα κεφαλίδας και τις εκδόσεις της δεξιότητας, τις εντολές
README και τα βοηθητικά παραδείγματα, χωρίς σύνδεση δικτύου.

## Πηγές

- [Μνήμη στο Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/what-is-memory)
- [Δημιουργία και χρήση μνήμης](https://learn.microsoft.com/azure/foundry/agents/how-to/memory-usage)
- [Δεξιότητες](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/skills)
- [Χρήση εργαλείων και δεξιοτήτων με το περιβάλλον Copilot](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Χρονοδιάγραμμα απόσυρσης μοντέλων](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [Μορφή Agent Skills](https://agentskills.io)

## Επόμενα βήματα

Επιστρέψτε στο [Μάθημα 5](../lesson-5-hosted-agents-production/README.md) για την αποθήκευση συνομιλιών ή
στο [Μάθημα 6](../lesson-6-toolbox/README.md) για να διαχειριστείτε εργαλεία και να προσαρτήσετε δεξιότητες σε εργαλειοθήκη.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Αποποίηση ευθυνών**:
Αυτό το έγγραφο έχει μεταφραστεί χρησιμοποιώντας την υπηρεσία μετάφρασης με τεχνητή νοημοσύνη [Co-op Translator](https://github.com/Azure/co-op-translator). Ενώ επιδιώκουμε την ακρίβεια, παρακαλούμε να έχετε υπόψη ότι οι αυτοματοποιημένες μεταφράσεις ενδέχεται να περιέχουν λάθη ή ανακρίβειες. Το πρωτότυπο έγγραφο στη μητρική του γλώσσα πρέπει να θεωρείται η αυθεντική πηγή. Για κρίσιμες πληροφορίες, συνιστάται επαγγελματική ανθρώπινη μετάφραση. Δεν φέρουμε ευθύνη για τυχόν παρεξηγήσεις ή λανθασμένες ερμηνείες που προκύπτουν από τη χρήση αυτής της μετάφρασης.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->