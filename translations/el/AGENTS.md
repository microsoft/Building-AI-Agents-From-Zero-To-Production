# AGENTS.md

Οδηγίες για πράκτορες κωδικοποίησης AI (και ανθρώπους που συνεισφέρουν) που εργάζονται σε αυτό το αποθετήριο. Αν είστε
αυτοματοποιημένος πράκτορας που κάνει αλλαγές εδώ, διαβάστε πρώτα αυτό το αρχείο και ακολουθήστε τις οδηγίες του.

## Τι είναι αυτό το αποθετήριο

**Δημιουργία πρακτόρων AI από το μηδέν έως την παραγωγή** είναι ένα εκπαιδευτικό πρόγραμμα της Microsoft. Διδάσκει στους προγραμματιστές
να σχεδιάζουν, να δημιουργούν, να αξιολογούν, να αναπτύσσουν και να λειτουργούν πράκτορες AI στο **Microsoft Foundry** χρησιμοποιώντας το
**Microsoft Agent Framework (MAF)**. Το περιεχόμενο είναι οργανωμένο ως μια σειρά μαθημάτων, καθένα με ένα
`README.md` και εκτελέσιμα δείγματα Python.

```
lesson-1-agent-design/            Use case + how to design effective agents
lesson-2-agent-development/       Build specialised agents with MAF (multiple runnable samples)
lesson-3-agent-evals/             Evaluations and observability
lesson-4-agentdeployment/         Deploy a hosted agent + OpenAI ChatKit front end
lesson-5-hosted-agents-production/ Hosted Agents vs Capability Hosts, BYO storage, governance
lesson-6-toolbox/                 Microsoft Toolbox: define + govern tools centrally
lesson-7-multi-agent-a2a/         Multi-agent orchestration over the A2A protocol
lesson-8-hosted-agents-on-aks/    Hosted agents on your own AKS cluster (preview) + AKS preflight check
lesson-9-agent-optimizer/         Improve an agent with the Agent Optimizer (preview)
lesson-10-routines/               Run agents on a schedule or an event with routines (preview)
lesson-11-voice-agents/           Voice agents: a managed voice agent and a no-microphone client
lesson-12-production-monitoring/  Tracing, KQL and continuous evaluation in production
lesson-13-agent-cicd/             Evaluation and smoke-test gates for agents in GitHub Actions
lesson-14-memory-and-skills/      Long-term memory and reusable skills (preview)
```

Έγγραφα ρίζας: `README.md` (ξεκινήστε εδώ), `MIGRATION-GUIDE.md` (λεπτομέρειες μετεγκατάστασης SDK), `CHANGELOG.md`.

## Βασικοί κανόνες

1. **Μην υποβάλλετε ποτέ μυστικά.** Μόνο τα `*.env.example` αρχεία παρακολουθούνται· τα πραγματικά `.env` αρχεία εξαιρούνται από το
   git. Μην ενσωματώνετε σταθερά τελικά σημεία, κλειδιά, διακριτικά ή συμβολοσειρές σύνδεσης σε δείγματα ή έγγραφα.
2. **Μην τροποποιείτε τα `translations/` ή τα `translated_images/`.** Αυτά δημιουργούνται αυτόματα από μια
   Ενέργεια GitHub μετάφρασης. Μην τα επεξεργάζεστε ποτέ χειροκίνητα· κάντε αλλαγές στην πηγή μόνο στα αρχεία μαθημάτων ανώτατου επιπέδου
   .
3. **Χωρίς παρωχημένα μοντέλα.** Χρησιμοποιήστε το **`gpt-5.1`** για συνομιλία/για αξιολόγηση και το **`gpt-5-codex`** για κώδικα.
   Μην **εισάγετε** το `gpt-4o`, `gpt-4.1`, ή οποιοδήποτε παρωχημένο μοντέλο, και μη χρησιμοποιείτε το *GitHub Models*
   (που αποσύρθηκε στις 30 Ιουλίου 2026) σύμφωνα με το δημοσιευμένο χρονοδιάγραμμα του Learn
   [το δημοσιευμένο χρονοδιάγραμμα του Learn](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule):
   στις 10 Δεκεμβρίου 2026, το `gpt-5-codex` αποσύρεται στις 17 Μαρτίου 2027 και το `gpt-5.1` στις 13 Ιουλίου 2027. Η εβδομαδιαία
   `check_model_lifecycle.py` εκτέλεση προειδοποιεί 180 ημέρες νωρίτερα και αποτυγχάνει 60 ημέρες νωρίτερα. Όταν συμβεί αυτό, αναπτύξτε το
   αντικαταστάτη, αλλάξτε τις προεπιλογές, τα `.env.example` αρχεία `azure.yaml` και τα έγγραφα μαζί και επαναλάβετε τους ζωντανούς ελέγχους των
   μαθημάτων πριν από τη συγχώνευση.
4. **Χρησιμοποιήστε την τρέχουσα επιφάνεια API του SDK.** Τα δείγματα στοχεύουν τα πακέτα στοιχείων του Agent Framework που είναι καρφιτσωμένα στο `requirements.txt`
   με το `FoundryChatClient` και το **Responses API**. Μην επαναφέρετε τα παλαιότερα
   `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` μοτίβα.
5. **Διατηρείτε την ορολογία ενημερωμένη**: *Microsoft Foundry* (όχι «Azure AI Foundry»), *Microsoft Agent
   Framework*, *Hosted Agents*, *Capability Hosts*, *Microsoft Toolbox*, *MCP / Hosted MCP*, *A2A*,
   *φιλοξενούμενος πράκτορας στο δικό σας σύμπλεγμα AKS (BYO AKS, σε προεπισκόπηση)*.

## Ρύθμιση

```bash
python -m venv .venv
# Windows:  .venv\Scripts\Activate.ps1
# macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt

az login                     # samples authenticate with your developer identity
cp .env.example .env         # then fill in your Foundry project endpoint + model
```

Απαιτήσεις: **Python 3.12+**, το **Azure CLI**, και πρόσβαση σε ένα **Microsoft Foundry** έργο
με ένα αναπτυγμένο μοντέλο της σειράς GPT-5. Το README κάθε μαθήματος παραθέτει τις δικές του προϋποθέσεις και τις μεταβλητές περιβάλλοντος
που χρειάζεται (δείτε το README του μαθήματος `.env.example` όπου υπάρχει).

## Εκτέλεση δειγμάτων

Τα περισσότερα δείγματα του μαθήματος 2 εκκινούν τοπικά το **DevUI** σε αποκλειστική θύρα (για παράδειγμα 8090–8096)· ο διακομιστής A2A
στο μάθημα 7 ακούει στη θύρα 9000. Ελέγξτε το docstring του δείγματος/και το README για την ακριβή εντολή
και τη θύρα. Επειδή τα δείγματα καλούν ζωντανά τελικά σημεία του Foundry, χρειάζονται έγκυρο `.env` και `az login`.

## Επικύρωση αλλαγών

Χρησιμοποιήστε τις [εντολές επικύρωσης στο README](./README.md#validate-the-samples).
Εκτελέστε κάθε σουίτα ελέγχων συμβολαίου Python στο δικό της περιβάλλον `requirements.txt`.

- **Στατικός έλεγχος (πρέπει να περνά πριν από την υποβολή της αλλαγής):** μεταγλωττίστε σε bytecode κάθε δείγμα.
  ```bash
  python -m py_compile $(git ls-files '*.py')
  ```
  Στο Windows PowerShell:
  ```powershell
  git ls-files '*.py' | ForEach-Object { python -m py_compile $_ }
  ```
- **Σύνδεσμοι Markdown:** Το CI ελέγχει όλο το Markdown της πηγής με το lychee. Ελέγξτε τις τοπικές άγκυρες εκτός σύνδεσης
  και τους δημόσιους συνδέσμους με το `.github/lychee.toml`.
- **Έλεγχοι συμβολαίων εκτός σύνδεσης:** `tests/test_repository_contracts.py` αποτυγχάνει η διαδικασία δημιουργίας όταν ένα azd
  `azure.yaml` παραπέμπει σε ανύπαρκτο έργο, σημείο εισόδου ή Dockerfile, διαβάζει μια μεταβλητή που δεν τεκμηριώνεται σε README ή
  `.env.example` τεκμηριώνεται, ή όταν λείπει μια σουίτα ελέγχων από τον πίνακα CI. Επίσης, σαρώνει τις πηγές για
  παρωχημένα μοντέλα, παλαιούς πελάτες, τελικά σημεία του GitHub Models και ζωντανά αναγνωριστικά ή μυστικά. Τα
  μηνύματά του κατονομάζουν το αρχείο και τον κανόνα, ποτέ την τιμή που εντοπίστηκε.
- **Ορισμοί azd και τεκμηριωμένες εντολές:** το `manifests` Η εργασία CI εγκαθιστά τις επεκτάσεις azd που παρατίθενται
  στο `.github/azd-extensions.txt`, εκτελεί το `azd ai agent doctor --local-only` σε κάθε `azure.yaml` που
  εντοπίζει και εκτελεί το `python .github/scripts/check_azd_docs.py`, το οποίο ελέγχει παραδείγματα Markdown και
  GitHub Actions `run:` εμποδίζει την εκτέλεση για `azd` εντολές, υποεντολές και σημαίες που λείπουν από το εγκατεστημένο
  CLI. Τα αιτήματα έλξης χρησιμοποιούν τις καρφιτσωμένες εκδόσεις azd και
  επεκτάσεων· το εβδομαδιαίο χρονοδιάγραμμα εκτελεί επίσης την πιο πρόσφατη έκδοση (`azd ext install
  microsoft.foundry`), ώστε μια αλλαγή upstream να εμφανιστεί εκεί πριν φτάσει στους εκπαιδευόμενους. Προσθέστε
  `docs-check: skip` στη γραμμή πριν από ένα μπλοκ κώδικα για να εξαιρέσετε ένα σκόπιμο παράδειγμα παρωχημένης εντολής.
  Τοπικά, εγκαταστήστε τις ίδιες επεκτάσεις και, στη συνέχεια, εκτελέστε το σκριπτ από τη ρίζα του αποθετηρίου.
- **Κύκλος ζωής μοντέλου:** σύμφωνα με το εβδομαδιαίο χρονοδιάγραμμα και στις μη αυτόματες εκτελέσεις (όχι στα αιτήματα έλξης, επειδή διαβάζει από το
  Microsoft Learn), `python .github/scripts/check_model_lifecycle.py` εντοπίζει κάθε όνομα μοντέλου που χρησιμοποιείται στις
  πηγές και το συγκρίνει με το χρονοδιάγραμμα απόσυρσης του Learn. Προειδοποιεί 180 ημέρες πριν από την απόσυρση και αποτυγχάνει
  60 ημέρες νωρίτερα ή όταν ένα μοντέλο έχει αποσυρθεί. Τα μοντέλα που απαγορεύει το μάθημα αγνοούνται.
- **Δοκιμή καπνού:** `.github/workflows/smoke-test-hosted-agent.yml` μπορεί να καλέσει μια υπάρχουσα φιλοξενούμενη ανάπτυξη,
  προεπιλεγμένης προτροπής ή διαχειριζόμενης υποδομής δοκιμών (`workflow_dispatch` στο `main`, με OIDC).
  Δεν απαιτούνται διαπιστευτήρια ή αναπτύξεις Azure για τους ελέγχους αιτημάτων έλξης. Το μάθημα φιλοξενίας AKS
  (Το μάθημα 8) καλύπτεται μόνο εκτός σύνδεσης: με δοκιμές μονάδων και `azd ai agent doctor --local-only`.

Το CI εντοπίζει αυτόματα τα `.py` αρχεία και τους `azure.yaml` ορισμούς, επομένως καλύπτονται νέα δείγματα χωρίς να χρειάζεται επεξεργασία της
ροής εργασιών. Μια νέα σουίτα ελέγχων (σε έναν `tests/` φάκελο δίπλα σε έναν `requirements.txt`) χρειάζεται μία καταχώριση στον
`python-samples` πίνακα· ο έλεγχος συμβολαίου αποτυγχάνει μέχρι να προστεθεί. Μην υποβάλλετε κώδικα που αποτυγχάνει
`py_compile`.

## Συμβάσεις υποβολών

- Δημιουργείτε εστιασμένες υποβολές με σαφή, προστακτικά μηνύματα.
- Συμπεριλάβετε την υπογραφή συν-συγγραφέα σε υποβολές με τη βοήθεια πράκτορα:
  ```
  Co-authored-by: Copilot App <223556219+Copilot@users.noreply.github.com>
  ```
- Μην υποβάλλετε προσωρινές μνήμες που δημιουργούνται αυτόματα, εικονικά περιβάλλοντα ή `.env` αρχεία (που εξαιρούνται από το git).

## Πού να κάνετε συγκεκριμένες αλλαγές

| Αλλαγή | Τοποθεσία |
|--------|----------|
| Αφήγηση μαθήματος / κείμενο μαθήματος | `lesson-*/README.md` (μόνο στην πηγή — ποτέ `translations/`) |
| Εκτελέσιμος κώδικας | `lesson-*/**.py`, `setup_vector_store.py` |
| Εξαρτήσεις | `requirements.txt` αρχεία (διατηρείτε τις εκδόσεις καρφιτσωμένες). Το Dependabot ανοίγει ομαδοποιημένες εβδομαδιαίες ενημερώσεις· συγχωνεύστε τες μόνο όταν περνά η ροή εργασιών επικύρωσης του μαθήματος |
| Τεκμηρίωση μεταβλητών περιβάλλοντος | `.env.example`, σε επίπεδο μαθήματος `.env.example` |
| CI / στατικός έλεγχος | `.github/workflows/` |
| Δεξιότητες μαθήματος για βοηθούς AI | `.github/skills/` |

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Αποποίηση ευθυνών**:
Αυτό το έγγραφο έχει μεταφραστεί χρησιμοποιώντας την υπηρεσία μετάφρασης με τεχνητή νοημοσύνη [Co-op Translator](https://github.com/Azure/co-op-translator). Ενώ επιδιώκουμε την ακρίβεια, παρακαλούμε να έχετε υπόψη ότι οι αυτοματοποιημένες μεταφράσεις ενδέχεται να περιέχουν λάθη ή ανακρίβειες. Το πρωτότυπο έγγραφο στη μητρική του γλώσσα πρέπει να θεωρείται η αυθεντική πηγή. Για κρίσιμες πληροφορίες, συνιστάται επαγγελματική ανθρώπινη μετάφραση. Δεν φέρουμε ευθύνη για τυχόν παρεξηγήσεις ή λανθασμένες ερμηνείες που προκύπτουν από τη χρήση αυτής της μετάφρασης.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->