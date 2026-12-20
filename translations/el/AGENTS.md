# AGENTS.md

Οδηγίες για πράκτορες κωδικοποίησης AI (και ανθρώπους που συνεισφέρουν) σε αυτό το αποθετήριο. Αν είστε
αυτοματοποιημένος πράκτορας που κάνει αλλαγές εδώ, διαβάστε πρώτα αυτό το αρχείο και ακολουθήστε τις οδηγίες του.

## Τι είναι αυτό το αποθετήριο

**Building AI Agents from Zero to Production** είναι ένα εκπαιδευτικό μάθημα της Microsoft. Διδάσκει στους προγραμματιστές
να σχεδιάζουν, να κατασκευάζουν, να αξιολογούν, να αναπτύσσουν και να λειτουργούν πράκτορες AI στο **Microsoft Foundry** χρησιμοποιώντας το
**Microsoft Agent Framework (MAF)**. Το περιεχόμενο είναι οργανωμένο σε μια σειρά μαθημάτων, καθένα από τα οποία περιλαμβάνει ένα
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

Έγγραφα στη ρίζα: `README.md` (ξεκινήστε από εδώ), `MIGRATION-GUIDE.md` (λεπτομέρειες μετεγκατάστασης SDK), `CHANGELOG.md`.

## Χρυσοί κανόνες

1. **Μην υποβάλλετε ποτέ μυστικά στο αποθετήριο.** Μόνο τα `*.env.example` αρχεία παρακολουθούνται από το Git· τα πραγματικά `.env` αρχεία αγνοούνται από το
   git. Μην ενσωματώνετε στα δείγματα ή στα έγγραφα τελικά σημεία, κλειδιά, διακριτικά ή συμβολοσειρές σύνδεσης.
2. **Μην τροποποιείτε τα `translations/` ή τα `translated_images/`.** Αυτά δημιουργούνται αυτόματα από μια
   ενέργεια GitHub για μετάφραση. Μην τα επεξεργάζεστε ποτέ με το χέρι· κάντε αλλαγές μόνο στα αρχεία μαθημάτων
   ανώτατου επιπέδου.
3. **Μην χρησιμοποιείτε παρωχημένα μοντέλα.** Χρησιμοποιήστε το **`gpt-5.1`** για συνομιλία/για αξιολόγηση και το **`gpt-5-codex`** για προγραμματισμό.
   Μην **εισάγετε** τα `gpt-4o`, `gpt-4.1`, ούτε οποιοδήποτε μοντέλο που έχει αποσυρθεί, και μην χρησιμοποιείτε *GitHub Models*
   (που αποσύρθηκε στις 30 Ιουλίου 2026) — όλα τα μοντέλα παρέχονται μέσω του Microsoft Foundry. Τα μοντέλα αποσύρονται σύμφωνα με το
   [δημοσιευμένο χρονοδιάγραμμα του Learn](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule):
   στις 10 Δεκεμβρίου 2026, το `gpt-5-codex` αποσύρεται στις 17 Μαρτίου 2027 και το `gpt-5.1` στις 13 Ιουλίου 2027. Η εβδομαδιαία
   `check_model_lifecycle.py` εκτέλεση προειδοποιεί 180 ημέρες νωρίτερα και αποτυγχάνει 60 ημέρες νωρίτερα. Όταν συμβεί αυτό, αναπτύξτε το
   αντικαταστάτη, αλλάξτε τις προεπιλογές, τα `.env.example` αρχεία, `azure.yaml` καθώς και τα έγγραφα από κοινού, και επαναλάβετε τους
   ζωντανούς ελέγχους των μαθημάτων πριν από τη συγχώνευση.
4. **Χρησιμοποιήστε την τρέχουσα επιφάνεια API του SDK.** Τα δείγματα στοχεύουν τα πακέτα στοιχείων του Agent Framework που είναι καρφιτσωμένα στο `requirements.txt`
   με `FoundryChatClient` και το **Responses API**. Μην επαναφέρετε τα παλαιότερα
   `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` μοτίβα.
5. **Διατηρείτε την ορολογία ενημερωμένη**: *Microsoft Foundry* (όχι «Azure AI Foundry»), *Microsoft Agent
   Framework*, *Hosted Agents*, *Capability Hosts*, *Microsoft Toolbox*, *MCP / Hosted MCP*, *A2A*,
   *φιλοξενούμενος πράκτορας στο δικό σας σύμπλεγμα AKS (BYO AKS, προεπισκόπηση)*.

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
που χρειάζεται (δείτε το αντίστοιχο επίπεδο μαθήματος `.env.example` όπου υπάρχει).

## Εκτέλεση δειγμάτων

Τα περισσότερα δείγματα του μαθήματος 2 εκκινούν ένα τοπικό **DevUI** σε μια αποκλειστική θύρα (για παράδειγμα 8090–8096)· ο
διακομιστής στο μάθημα 7 ακούει στη θύρα 9000. Ελέγξτε το docstring του κάθε δείγματος/και το README για την ακριβή εντολή
και τη θύρα. Επειδή τα δείγματα καλούν ενεργά τελικά σημεία του Foundry, χρειάζονται ένα έγκυρο `.env` και `az login`.

## Επικύρωση αλλαγών

Χρησιμοποιήστε τις [εντολές επικύρωσης στο README](./README.md#validate-the-samples).
Εκτελέστε κάθε σουίτα δοκιμών συμβολαίου Python στο δικό της περιβάλλον `requirements.txt`.

- **Ο στατικός έλεγχος (πρέπει να επιτυγχάνει πριν από την υποβολή):** μεταγλωττίστε σε bytecode κάθε δείγμα.
  ```bash
  python -m py_compile $(git ls-files '*.py')
  ```
  Στο Windows PowerShell:
  ```powershell
  git ls-files '*.py' | ForEach-Object { python -m py_compile $_ }
  ```
- **Σύνδεσμοι Markdown:** Το CI ελέγχει όλο το Markdown του πηγαίου κώδικα χρησιμοποιώντας το lychee. Ελέγξτε τους τοπικούς συνδέσμους αγκυρών εκτός σύνδεσης
  και τους δημόσιους συνδέσμους με το `.github/lychee.toml`.
- **Δοκιμές συμβολαίου εκτός σύνδεσης:** `tests/test_repository_contracts.py` αποτυγχάνει την κατασκευή όταν ένα azd
  `azure.yaml` παραπέμπει σε ανύπαρκτο έργο, σημείο εισόδου ή Dockerfile, διαβάζει μια μεταβλητή που δεν τεκμηριώνεται από κανένα README ή
  `.env.example` από το αντίστοιχο αρχείο, ή όταν λείπει μια σουίτα δοκιμών από τον πίνακα CI. Επίσης, σαρώνει τον πηγαίο κώδικα για
  παρωχημένα μοντέλα, παλαιούς πελάτες, τελικά σημεία του GitHub Models και ενεργά αναγνωριστικά ή μυστικά. Τα
  μηνύματά του αναφέρουν το αρχείο και τον κανόνα, ποτέ την τιμή που εντοπίστηκε.
- **Ορισμοί azd και τεκμηριωμένες εντολές:** Η `manifests` εργασία CI εγκαθιστά τις επεκτάσεις azd που αναφέρονται
  στο `.github/azd-extensions.txt`και εκτελεί το `azd ai agent doctor --local-only` σε κάθε `azure.yaml` στοιχείο που
  εντοπίζει, καθώς και το `python .github/scripts/check_azd_docs.py`που ελέγχει παραδείγματα Markdown και
  μπλοκ GitHub Actions `run:` για `azd` εντολές, υποεντολές και σημαίες που απουσιάζουν από το εγκατεστημένο
  CLI. Τα αιτήματα αλλαγών χρησιμοποιούν τις καρφιτσωμένες εκδόσεις azd και
  επεκτάσεων· το εβδομαδιαίο χρονοδιάγραμμα εκτελεί επίσης την πιο πρόσφατη έκδοση (`azd ext install
  microsoft.foundry`), ώστε μια αλλαγή upstream να εμφανιστεί εκεί πριν φτάσει στους εκπαιδευόμενους. Τοποθετήστε
  `docs-check: skip` στη γραμμή πριν από ένα μπλοκ κώδικα, για να εξαιρέσετε ένα σκόπιμο παράδειγμα παρωχημένης εντολής.
  Τοπικά, εγκαταστήστε τις ίδιες επεκτάσεις και έπειτα εκτελέστε το σενάριο από τη ρίζα του αποθετηρίου.
- **Κύκλος ζωής μοντέλων:** στο εβδομαδιαίο χρονοδιάγραμμα και στις μη αυτόματες εκτελέσεις (όχι στα αιτήματα αλλαγών, επειδή διαβάζει το
  Microsoft Learn), `python .github/scripts/check_model_lifecycle.py` εντοπίζει κάθε όνομα μοντέλου που χρησιμοποιείται στον
  πηγαίο κώδικα και το συγκρίνει με το χρονοδιάγραμμα απόσυρσης του Learn. Προειδοποιεί 180 ημέρες πριν από την απόσυρση και αποτυγχάνει
  60 ημέρες πριν από αυτήν ή όταν αποσυρθεί ένα μοντέλο. Τα μοντέλα που απαγορεύονται στο μάθημα αγνοούνται.
- **Δοκιμή καπνού:** `.github/workflows/smoke-test-hosted-agent.yml` μπορεί να επικαλεστεί μια υπάρχουσα φιλοξενούμενη,
  προεπιλεγμένη προτροπή ή ανάπτυξη διαχειριζόμενου harness (`workflow_dispatch` στο `main`, OIDC).
  Οι έλεγχοι αιτημάτων αλλαγών δεν απαιτούν διαπιστευτήρια ή αναπτύξεις Azure. Το μάθημα φιλοξενίας AKS
  (Μάθημα 8) καλύπτεται μόνο εκτός σύνδεσης: με δοκιμές μονάδων και `azd ai agent doctor --local-only`.

Το CI εντοπίζει αυτόματα `.py` αρχεία και `azure.yaml` ορισμούς, ώστε να καλύπτονται νέα δείγματα χωρίς τροποποίηση της
ροής εργασιών. Μια νέα σουίτα δοκιμών (σε έναν `tests/` φάκελο δίπλα σε ένα `requirements.txt`) χρειάζεται μία καταχώριση στον
`python-samples` πίνακα· η δοκιμή συμβολαίου αποτυγχάνει μέχρι να προστεθεί. Μην υποβάλλετε κώδικα που αποτυγχάνει
`py_compile`.

## Συμβάσεις υποβολής αλλαγών

- Δημιουργείτε εστιασμένες υποβολές με σαφή, προστακτικά μηνύματα.
- Συμπεριλάβετε την ένδειξη συν-συγγραφέα στις υποβολές με συνδρομή πράκτορα:
  ```
  Co-authored-by: Copilot App <223556219+Copilot@users.noreply.github.com>
  ```
- Μην υποβάλλετε προσωρινές μνήμες που δημιουργούνται, εικονικά περιβάλλοντα ή `.env` αρχεία (που αγνοούνται από το Git).

## Πού να κάνετε συγκεκριμένες αλλαγές

| Αλλαγή | Τοποθεσία |
|--------|----------|
| Αφήγηση μαθήματος / κείμενο μαθήματος | `lesson-*/README.md` (μόνο στον πηγαίο κώδικα — ποτέ `translations/`) |
| Εκτελέσιμος κώδικας | `lesson-*/**.py`, `setup_vector_store.py` |
| Εξαρτήσεις | `requirements.txt` αρχεία (διατηρήστε τις εκδόσεις καρφιτσωμένες). Το Dependabot ανοίγει ομαδοποιημένες εβδομαδιαίες ενημερώσεις· συγχωνεύστε τις μόνο όταν περάσει η ροή εργασιών επικύρωσης του μαθήματος |
| Τεκμηρίωση μεταβλητών περιβάλλοντος | `.env.example`, σε επίπεδο μαθήματος `.env.example` |
| CI / στατικός έλεγχος | `.github/workflows/` |
| Δεξιότητες μαθημάτων για βοηθούς AI | `.github/skills/` |

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Αποποίηση ευθυνών**:
Αυτό το έγγραφο έχει μεταφραστεί χρησιμοποιώντας την υπηρεσία μετάφρασης με τεχνητή νοημοσύνη [Co-op Translator](https://github.com/Azure/co-op-translator). Ενώ επιδιώκουμε την ακρίβεια, παρακαλούμε να έχετε υπόψη ότι οι αυτοματοποιημένες μεταφράσεις ενδέχεται να περιέχουν λάθη ή ανακρίβειες. Το πρωτότυπο έγγραφο στη μητρική του γλώσσα πρέπει να θεωρείται η αυθεντική πηγή. Για κρίσιμες πληροφορίες, συνιστάται επαγγελματική ανθρώπινη μετάφραση. Δεν φέρουμε ευθύνη για τυχόν παρεξηγήσεις ή λανθασμένες ερμηνείες που προκύπτουν από τη χρήση αυτής της μετάφρασης.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->