# Μάθημα 8: Φιλοξενούμενοι agent στο δικό σας σύμπλεγμα AKS (Προεπισκόπηση)

Στο [Μάθημα 4](../lesson-4-agentdeployment/README.md) αναπτύξατε έναν φιλοξενούμενο agent και το Microsoft
Foundry τον εκτέλεσε για εσάς. Στο [Μάθημα 5](../lesson-5-hosted-agents-production/README.md) μάθατε
πώς να τον διαχειρίζεστε. Για πολλές ομάδες, αυτό είναι το κατάλληλο σημείο για να σταματήσουν.

Ορισμένοι οργανισμοί έχουν μία επιπλέον απαίτηση: **οι φόρτοι εργασίας των agent πρέπει να εκτελούνται μέσα στο
όριο Kubernetes που ήδη διαχειρίζονται**, με το δικό τους δίκτυο, τις πολιτικές, την παρακολούθηση και τον
προγραμματισμό χωρητικότητας. Η δυνατότητα του Foundry για **φιλοξενούμενο agent στο δικό σας σύμπλεγμα AKS** που ονομάζεται επίσης
**φέρτε το δικό σας AKS (BYO AKS)**, έχει σχεδιαστεί γι’ αυτήν την περίπτωση. Ο agent σας εκτελείται σε ένα σύμπλεγμα
Azure Kubernetes Service (AKS) που σας ανήκει, ενώ το **Foundry Agent Service παραμένει το σημείο όπου
τον αναπτύσσετε, διαχειρίζεστε τις εκδόσεις του και τον καλείτε**.

> **Προεπισκόπηση.** Η φιλοξενία agent στο δικό σας σύμπλεγμα AKS είναι σε **δημόσια προεπισκόπηση**. Ισχύουν οι
> [Συμπληρωματικοί όροι χρήσης για τις προεπισκοπήσεις του Microsoft Azure](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> η διαθέσιμη λειτουργικότητα μπορεί να αλλάξει και το ίδιο το δείγμα της Microsoft περιγράφεται ως *μη* ένα
> πρότυπο έτοιμο για παραγωγή. Απαιτεί επίσης συνδρομή και περιοχή όπου είναι ενεργοποιημένη η
> προεπισκόπηση. Οι κόμβοι AKS, η ανάπτυξη μοντέλου, το μητρώο κοντέινερ, ο χώρος αποθήκευσης και τα δεδομένα τηλεμετρίας επιφέρουν όλα
> **χρεώσεις Azure**.

> **Τι έχει επικυρωθεί σε αυτό το αποθετήριο.** Το εργαλείο προελέγχου, ο agent δείγματος, το
> μανιφέστο και οι δοκιμές αυτού του μαθήματος καλύπτονται από ελέγχους CI εκτός σύνδεσης, χωρίς λογαριασμό Azure.
> Η εικόνα κοντέινερ δημιουργήθηκε τοπικά: `/readiness` επέστρεψε HTTP 200 και ο έλεγχος εύρυθμης λειτουργίας του Docker
> ολοκληρώθηκε με επιτυχία. Η ροή εργασίας που φιλοξενείται στο GitHub δεν έχει εκτελεστεί ακόμη. Τα βήματα
> προμήθειας, ανάπτυξης και επαλήθευσης συμπλέγματος ακολουθούν το Microsoft Learn και το
> επίσημο δείγμα, αλλά αυτό το μάθημα δεν τα έχει **εκτελέσει από άκρη σε άκρη**: απαιτούν συνδρομή με ενεργοποιημένη την προεπισκόπηση και
> χρεώσιμους κόμβους AKS. Ειδικότερα, η `gpt-5.1` ανάπτυξη με
> `FoundryChatClient` είναι η επιλογή αυτού του μαθήματος· το επίσημο δείγμα χρησιμοποιεί `gpt-oss-120b`. Ελέγξτε το
> [άρθρο διαθεσιμότητας δυνατοτήτων](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
> για την τρέχουσα κατάσταση πριν βασίσετε τον σχεδιασμό σας σε μια δυνατότητα.

## Μαθησιακοί στόχοι

Μέχρι το τέλος αυτού του μαθήματος θα μπορείτε να:

- Αποφασίζετε πότε να φιλοξενείτε έναν agent στο **δικό σας σύμπλεγμα AKS** αντί να χρησιμοποιείτε φιλοξενία με διαχείριση από το Foundry.
- Εξηγείτε **ποιος διαχειρίζεται τι** (—το Foundry, εσείς και το Azure—) και ποιες **ταυτότητες** εμπλέκονται.
- Απαριθμείτε τους **περιορισμούς της προεπισκόπησης** που επηρεάζουν τον σχεδιασμό σας προτού ξεκινήσετε την υλοποίηση.
- **Ελέγχετε ένα σύμπλεγμα AKS** σύμφωνα με τις τεκμηριωμένες απαιτήσεις, χρησιμοποιώντας ένα εκτελέσιμο εργαλείο προελέγχου.
- Διαβάζετε ένα `azure.yaml` που συνδέει ένα έργο Foundry με ένα σύμπλεγμα και αναπτύσσει ένα **κοντέινερ**
  με φιλοξενούμενο agent.
- Αναπτύσσετε, καλείτε και παρακολουθείτε τον agent και γνωρίζετε ποια μέρη πρέπει να παρακολουθείτε μόνοι σας.

---

## Προαπαιτούμενα

1. Ολοκληρώσατε το [Μάθημα 4](../lesson-4-agentdeployment/README.md) (και γνωρίζετε τι είναι ένας φιλοξενούμενος agent)
   και διαβάσατε το [Μάθημα 5](../lesson-5-hosted-agents-production/README.md).
2. Μια συνδρομή και περιοχή Azure **με ενεργοποιημένη την προεπισκόπηση BYO AKS**. Για να επιτρέψετε στο Foundry να δημιουργήσει
   τις υποστηρικτικές ταυτότητες και αναθέσεις ρόλων, ο λογαριασμός σας χρειάζεται **Owner**, ή
   **Contributor** και **Role Based Access Control Administrator**, στη συνδρομή.
   Ένας διαχειριστής μπορεί να τα προετοιμάσει εκ των προτέρων· ανατρέξτε στην ενότητα
   [μη αυτόματη προετοιμασία πόρων](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources).
3. Όριο για μια ανάπτυξη `gpt-5.1` Global Standard και για τη δεξαμενή κόμβων agent του AKS.
4. Τοπικά εργαλεία: Azure CLI, **Azure Developer CLI (`azd`) 1.27.1 ή νεότερη έκδοση**, Python 3.13,
   `kubectl` και Azure `kubelogin`.
5. Οι επεκτάσεις που χρησιμοποιεί η προεπισκόπηση:

   ```bash
   az extension add --name aks-preview --upgrade
   az extension add --name application-insights --upgrade
   azd extension install microsoft.foundry --source azd
   ```

Για τα μέρη αυτού του μαθήματος που εκτελούνται εκτός σύνδεσης, (το εργαλείο προελέγχου και τις δοκιμές,) χρειάζεστε μόνο τις εξαρτήσεις του μαθήματος
από τη ρίζα του αποθετηρίου (`python -m pip install -r requirements.txt`).

---

## 1. Γιατί να φιλοξενήσετε agent στο δικό σας σύμπλεγμα AKS;

Σκεφτείτε το ως επιλογή του **πού εκτελείται ο υπολογισμός**. Ο κώδικας του agent, το πρωτόκολλο Responses και
ο τρόπος κλήσης του agent παραμένουν ίδια. Αλλάζει μόνο ο κάτοχος των υποκείμενων μηχανημάτων.

| Επιλογή... | Πότε |
|---|---|
| **Φιλοξενία με διαχείριση από το Foundry** (Μαθήματα 4 και 5) | Θέλετε την ελάχιστη δυνατή λειτουργική επιβάρυνση. Η Microsoft εκτελεί την υποδομή φιλοξενίας. Αυτή είναι η προεπιλεγμένη επιλογή και διαθέτει τις περισσότερες δυνατότητες. |
| **Το δικό σας σύμπλεγμα AKS** (αυτό το μάθημα) | Η πολιτική απαιτεί οι φόρτοι εργασίας να εκτελούνται εντός του ορίου Kubernetes σας· έχετε ήδη πρακτικές διακυβέρνησης AKS, δικτύωσης, παρακολούθησης και διαχείρισης χωρητικότητας· ή χρειάζεστε δίκτυο, ταυτότητες, χώρο αποθήκευσης και μητρώο με διαχείριση από τον πελάτη για τον υπολογισμό του agent. |

Η ευθύνη είναι **κοινή**:

| Η Microsoft διαχειρίζεται | Εσείς διαχειρίζεστε |
|---|---|
| το Foundry Agent Service και τα API του | το σύμπλεγμα AKS, τις δεξαμενές κόμβων, τις εκδόσεις Kubernetes και τις εικόνες κόμβων |
| την ανάπτυξη και ενημέρωση των στοιχείων του Foundry που είναι εγκατεστημένα στο σύμπλεγμά σας | τα εικονικά δίκτυα, το DNS, τις διαδρομές, τα τείχη προστασίας και τα ιδιωτικά τελικά σημεία |
| τον ενορχηστρωτή agent και τη δρομολόγηση κλήσεων με έλεγχο ταυτότητας | τις διαχειριζόμενες ταυτότητες, τις αναθέσεις ρόλων, τον χώρο αποθήκευσης και το Azure Container Registry |
| την εύρυθμη λειτουργία της υπηρεσίας Foundry | τον κώδικα agent, τις εικόνες κοντέινερ, τη χωρητικότητα του συμπλέγματος και τη δική σας παρακολούθηση |

> **Βασικό σημείο:** Το BYO AKS μεταφέρει τις **λειτουργίες** σε εσάς. Αν κανείς στην ομάδα σας δεν θέλει να εφαρμόζει ενημερώσεις στις
> εικόνες κόμβων και να προσαρμόζει το μέγεθος των δεξαμενών κόμβων, παραμείνετε στη φιλοξενία με διαχείριση από το Foundry.

---

## 2. Πώς λειτουργεί

Το Foundry παραμένει το **σημείο εισόδου της υπηρεσίας**. Ο agent εκτελείται ως φόρτος εργασίας Kubernetes σε μια
ειδική, απομονωμένη δεξαμενή κόμβων στο σύμπλεγμά σας. Τα στοιχεία που εγκαθιστά το Foundry (μια επέκταση AKS)
μετατρέπουν τις αναπτύξεις agent σε πόρους Kubernetes και δρομολογούν τα αιτήματα προς αυτούς.

```mermaid
flowchart LR
    Client[Your app or azd] -->|invoke| FAS[Foundry Agent Service]
    subgraph YOURS["Your Azure subscription"]
        subgraph AKS["Your AKS cluster"]
            Router[foundry-router]
            Pool["Agent node pool<br/>(Kata sandbox)"]
        end
        ACR[(Container Registry)]
        Store[(Session snapshot storage)]
        Model[(Model deployment)]
    end
    FAS -->|authenticated request| Router --> Pool
    Pool -->|workload identity| Model
    Pool --> Store
    ACR -->|kubelet pulls image| Pool
```

Πέντε ταυτότητες διατηρούν χωριστές τις αρμοδιότητες. Αν γνωρίζετε ποια είναι ποια, γλιτώνετε ώρες
εντοπισμού σφαλμάτων:

| Ταυτότητα | Σκοπός |
|---|---|
| **Εσείς (ο διαχειριστής)** | Δημιουργείτε τη διαμόρφωση φιλοξενίας και αναπτύσσετε agent. Δεν χρησιμοποιείστε από τον agent που εκτελείται. |
| **Διαχειριζόμενη ταυτότητα φιλοξενίας** | Το Foundry τη χρησιμοποιεί για την εγκατάσταση και διαχείριση των στοιχείων του Foundry στο σύμπλεγμά σας. |
| **Διαχειριζόμενη ταυτότητα φόρτου εργασίας** | Χρησιμοποιείται από τους φόρτους εργασίας agent για πρόσβαση στον χώρο αποθήκευσης στιγμιότυπων περιόδου λειτουργίας. |
| **Ταυτότητα kubelet του AKS** | Πιστοποιεί τον κόμβο όταν ανακτά την εικόνα agent από το Azure Container Registry. Το κοντέινερ του agent δεν ανακτά τη δική του εικόνα. |
| **Ταυτότητα παρουσίας agent** | Η ταυτότητα του ίδιου του ανεπτυγμένου agent. Χρειάζεται πρόσβαση στο **μοντέλο**. |

Οι περίοδοι λειτουργίας agent αναστέλλονται και επαναφέρονται αρχειοθετώντας τον αρχικό κατάλογο κάθε περιόδου λειτουργίας σε έναν
λογαριασμό αποθήκευσης **που σας ανήκει**. Η Microsoft διαχειρίζεται τα περιεχόμενά του, τα οποία μπορεί να αλλάξουν ή να διαγραφούν
χωρίς προειδοποίηση. Αντιμετωπίστε τον ως κατάσταση της πλατφόρμας, όχι ως χώρο για δικά σας δεδομένα.

Διαβάστε το πλήρες [άρθρο αρχιτεκτονικής](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
για τις ροές δικτύου, το εσωτερικό TLS και τη διαχείριση πιστοποιητικών.

---

## 3. Ελέγξτε τους περιορισμούς πριν ξεκινήσετε

Πολλές δυνατότητες φιλοξενούμενων agent λειτουργούν με τον ίδιο τρόπο και στις δύο επιλογές φιλοξενίας, αλλά όχι όλες. Σχεδιάστε λαμβάνοντας
υπόψη αυτές τις διαφορές (κατάσταση στην προεπισκόπηση του Δεκεμβρίου 2026· ελέγχετε πάντα ξανά το
[άρθρο διαθεσιμότητας δυνατοτήτων](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)).

**Δεν υποστηρίζεται στην προεπισκόπηση:**

- **Ανάπτυξη από πηγαίο κώδικα.** Το `azure.yaml` του Μαθήματος 4 `codeConfiguration`χρησιμοποιεί. Στο AKS
  πρέπει να παρέχετε μια **εικόνα κοντέινερ** αντί γι’ αυτό, γι’ αυτό το μάθημα έχει το δικό του
  [`Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile).
- Άμεση δημοσίευση στο Microsoft 365 Copilot και το Teams.
- Εντολές υπολογισμού περιόδου λειτουργίας και εκτεθειμένες θύρες περιόδου λειτουργίας.
- Διακυβέρνηση Azure Policy για εξερχόμενη κίνηση, στιγμιότυπα μνήμης κατά την εκκίνηση και ιδιωτικό κατάλογο δεξιοτήτων.
- Το **Microsoft Copilot harness**. είναι περιβάλλον εκτέλεσης για agent προτροπών (δείτε το
  [Μάθημα 5](../lesson-5-hosted-agents-production/README.md#2-hosted-agent-prompt-agent-or-copilot-harness)),
  οπότε δεν ισχύει εδώ.

**Διατίθεται, με διαφορές:**

- Οι ταυτόχρονες περίοδοι λειτουργίας εξαρτώνται από **τη χωρητικότητα της δεξαμενής κόμβων**, και όχι από κάποιο σταθερό όριο της πλατφόρμας.
- Η πολιτική εξερχόμενης κίνησης δικτύου είναι διαθέσιμη, εκτός από κεφαλίδες που βασίζονται σε μυστικά.
- Το Terraform λειτουργεί ως **αυτόνομο** Terraform, αλλά όχι μέσω `azd`.
- Τα μητρώα τρίτων (JFrog, Harbor) λειτουργούν μέσω ενός παρόχου διαπιστευτηρίων Kubernetes που
  εγκαθιστάτε στους κόμβους.

**Γνωστό ζήτημα:** στις περιοχές Japan West, Poland Central, Switzerland West, UK West και West Central US,
η κίνηση από το Foundry προς το σύμπλεγμά σας χρησιμοποιεί το **δημόσιο** δίκτυο, ακόμη και με προσαρμοσμένο εικονικό
δίκτυο.

---

## 4. Βήμα 1: Ελέγξτε το σύμπλεγμά σας

Ένα σύμπλεγμα που είναι σχεδόν σωστό αποτυγχάνει αργά και με καθυστέρηση. Η προεπισκόπηση απαιτεί συγκεκριμένες ρυθμίσεις, γι’ αυτό
ελέγξτε τες πρώτα. Αυτό το μάθημα περιλαμβάνει το [`aks_preflight.py`](../../../lesson-8-hosted-agents-on-aks/aks_preflight.py), ένα μικρό εργαλείο που
διαβάζει την έξοδο του `az aks show` και αναφέρει κάθε τεκμηριωμένη απαίτηση ως **PASS**, **FAIL**
ή **WARN**.

| Τομέας | Απαίτηση |
|---|---|
| Σύμπλεγμα | AKS **Standard** (και όχι Automatic), Kubernetes **1.31 ή νεότερη έκδοση**, διαχειριζόμενη ταυτότητα (και όχι κύρια υπηρεσίας) |
| Δικτύωση | **Azure CNI Overlay** ή **Azure CNI Pod Subnet**, με **πολιτική δικτύου** ενεργοποιημένη (Τα kubenet και Azure CNI Node Subnet αποτυγχάνουν) |
| Ταυτότητα | **εκδότης OIDC** και **Workload Identity** ενεργοποιημένα |
| Δεξαμενή agent | Μια αποκλειστική **User** δεξαμενή σε **Azure Linux** με **`KataVmIsolation`**, τουλάχιστον έναν κόμβο, εικόνα κόμβου `AKSAzureLinux-V3katagen2-202608.14.0` ή νεότερη έκδοση και την ετικέτα `agents.ai.azure.com/sandbox-node=true` |
| Κατάσταση | Το σύμπλεγμα **και** η δεξαμενή agent αναφέρουν και τα δύο `Succeeded` |
| Περιοχή | Το σύμπλεγμα βρίσκεται στην **ίδια περιοχή** με τον λογαριασμό Foundry, στην ίδια συνδρομή |

Εκτελέστε το στο σύμπλεγμά σας (είναι μόνο για ανάγνωση, καλεί μόνο `az aks show`):

```bash
python lesson-8-hosted-agents-on-aks/aks_preflight.py \
  --resource-group <aks-resource-group> --name <aks-name> --foundry-location <region>
```

Ή εκτελέστε το σε αποθηκευμένη έξοδο, χωρίς καθόλου πρόσβαση στο Azure:

```bash
az aks show --resource-group <aks-resource-group> --name <aks-name> --output json > cluster.json
python lesson-8-hosted-agents-on-aks/aks_preflight.py --cluster-json cluster.json
```

Έτσι μοιάζει ένα σύμπλεγμα με μερικά λάθη (αυτό είναι ένα συνθετικό παράδειγμα):

```text
AKS preflight for cluster 'aks-demo'
[PASS] Kubernetes version: 1.36.3 meets the 1.31 minimum
[PASS] AKS Standard: SKU Base is supported
[FAIL] Network plugin: kubenet isn't supported; use Azure CNI Overlay or Azure CNI Pod Subnet (kubenet and Azure CNI Node Subnet fail)
[FAIL] Network policy: Network policy is not enabled on the cluster
[PASS] Cluster identity: Managed identity (SystemAssigned)
[FAIL] OIDC issuer: Enable the OIDC issuer (--enable-oidc-issuer)
[PASS] Workload Identity: Enabled
[PASS] Cluster provisioning: Succeeded
[PASS] Agent pool 'sandbox': mode: User mode
[PASS] Agent pool 'sandbox': OS: Azure Linux
[PASS] Agent pool 'sandbox': Kata isolation: workloadRuntime KataVmIsolation
[PASS] Agent pool 'sandbox': nodes: 1 node(s)
[FAIL] Agent pool 'sandbox': node image: AKSAzureLinux-V3katagen2-202607.30.1 is older than AKSAzureLinux-V3katagen2-202608.14.0; upgrade the node image
[PASS] Agent pool 'sandbox': provisioning: Succeeded
[PASS] Region match: Cluster and Foundry account are both in westus2
11 passed, 4 failed, 0 warning(s)
```

Ο κωδικός εξόδου είναι `0` όταν δεν υπάρχουν αποτυχίες, `1` όταν αποτυγχάνει μια απαίτηση και `2` όταν δεν είναι δυνατή η ανάγνωση του συμπλέγματος, ώστε να μπορείτε να το χρησιμοποιήσετε σε μια διοχέτευση. Δεν εμφανίζει ποτέ αναγνωριστικά συνδρομής ή πόρων.
Δεν εκτυπώνει ποτέ αναγνωριστικά συνδρομής ή πόρων.

> **Ένα επιτυχές αποτέλεσμα είναι απαραίτητο, αλλά όχι επαρκές.** Το εργαλείο δεν ελέγχει τη δικτύωση και τους
> κανόνες τείχους προστασίας, τα δικαιώματα, τα όρια ή την ενεργοποίηση της προεπισκόπησης.

Δεν έχετε συμβατό σύμπλεγμα; Το επίσημο αποθετήριο δείγματος
[`Azure-Samples/foundry-hosted-agents-on-your-aks`](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks),
περιλαμβάνει ένα `provision_aks` σενάριο που δημιουργεί ένα (Azure CNI Overlay, OIDC, Workload Identity
και μια δεξαμενή sandbox Kata). Εκτελέστε το μία φορά χωρίς `-Apply` για να ελέγξετε πρώτα το σχέδιο και μετά εκτελέστε
τον προέλεγχο στο αποτέλεσμα.

---

## 5. Βήμα 2: Σχεδιάστε τη δικτύωση και τα δικαιώματα

Το Foundry πρέπει να έχει πρόσβαση στο σύμπλεγμά σας και οι agent σας πρέπει να έχουν πρόσβαση στις εξαρτήσεις τους. Εξετάστε τους
[κανόνες δικτύου και τείχους προστασίας](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
**πριν** από την προμήθεια. Τα σημεία που έχουν συνήθως τη μεγαλύτερη σημασία:

- **Εισερχόμενη κίνηση.** Το Foundry αποκτά πρόσβαση στην `foundry-router` υπηρεσία στο σύμπλεγμα. Με ιδιωτική
  δικτύωση, επιτρέψτε TCP 443 από το εκχωρημένο υποδίκτυο Foundry (με `/27` ίσο ή μεγαλύτερο υποδίκτυο
  που έχει εκχωρηθεί `Microsoft.App/environments`) στον εσωτερικό εξισορροπητή φόρτου. Αν ο λογαριασμός Foundry
  δεν χρησιμοποιεί εισαγωγή ιδιωτικού εικονικού δικτύου (και στις παρακάτω περιοχές με γνωστά ζητήματα,),
  το Foundry χρησιμοποιεί έναν **δημόσιο** εξισορροπητή φόρτου: επιτρέψτε TCP 443 προς τη διεύθυνσή του από την
  `AzureMachineLearning` ετικέτα υπηρεσίας (`AzureCloud` στις περιοχές East US 2 και Sweden Central), και μην
  τοποθετείτε μπροστά του διακομιστή μεσολάβησης ή τείχος προστασίας εφαρμογών web που τερματίζει το TLS.
- **Εξερχόμενη κίνηση.** Επιτρέψτε την επέκταση AKS, το Microsoft Container Registry, το Microsoft Entra ID,
  το μητρώο σας, τον χώρο αποθήκευσης στιγμιότυπων περιόδου λειτουργίας, την τηλεμετρία και τα τελικά σημεία του Foundry. Μην εφαρμόζετε
  επιθεώρηση TLS στο επίπεδο ελέγχου AKS, το Microsoft Container Registry ή τη σύνδεση στο Entra.
- **Ο αποκλεισμός αυτών των τελικών σημείων μπορεί να προκαλέσει λήξη χρονικού ορίου κατά την προμήθεια ή την ενημέρωση επεκτάσεων**, οπότε μια
  κολλημένη `azd provision` συχνά υποδηλώνει πρόβλημα τείχους προστασίας.

---

## 6. Βήμα 3: Διαβάστε τον agent και το μανιφέστο

Το δείγμα είναι σκόπιμα μικρό, ώστε η **φιλοξενία** να είναι το μάθημα και όχι ο agent.

**[`agent/main.py`](../../../lesson-8-hosted-agents-on-aks/agent/main.py)** είναι ένας κανονικός agent του Microsoft Agent Framework, ο οποίος εξυπηρετείται από το
`ResponsesHostServer`, όπως ακριβώς στο Μάθημα 4. Η μόνη προσθήκη είναι ένα εργαλείο, το
`describe_runtime`, που αναφέρει στοιχεία για τη διεργασία που απαντά στο (όνομα κεντρικού υπολογιστή, έκδοση Python
και αν υπάρχουν μεταβλητές υπηρεσίας Kubernetes). Οι οδηγίες λένε στο μοντέλο να αναφέρει
μόνο ό,τι επιστρέφει το εργαλείο, επομένως ο agent δεν *ισχυρίζεται* ότι εκτελείται στο AKS χωρίς αποδεικτικά στοιχεία.

**[`agent/Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile)** δημιουργεί την εικόνα. Μια εικόνα φιλοξενούμενου agent πρέπει να ακούει
στη θύρα **8088** και να απαντά `/readiness`, όπως αυτή του Μαθήματος 4.

**[`azure.yaml`](../../../lesson-8-hosted-agents-on-aks/azure.yaml)** είναι το σημείο όπου εμφανίζεται το BYO AKS. Σημασία έχουν τρία μέρη:

```yaml
services:
  ai-project:
    host: azure.ai.project
    agentHosting:
      clusterResourceId: ${AKS_RESOURCE_ID}   # connects the Foundry project to your cluster
    deployments:
      - name: gpt-5.1                         # azd creates the model deployment
        ...
  aks-agent:
    host: azure.ai.agent
    kind: hosted
    project: agent
    docker:
      path: Dockerfile
      remoteBuild: true                       # build the image in ACR, not on your machine
```

- `agentHosting.clusterResourceId` υποδεικνύει `azd` σε ποιο σύμπλεγμα θα συνδεθεί το έργο Foundry.
  Χωρίς αυτό, το `azd` δεν δημιουργεί αυτήν τη σύνδεση. (Αν δημιουργήσετε τον πόρο Foundry στην
  πύλη Azure και επιλέξετε **Συνδεδεμένο σύμπλεγμα AKS**, η πύλη πραγματοποιεί τη σύνδεση και μπορείτε να
  αφαιρέσετε αυτό το τμήμα.)
- `docker` με `remoteBuild: true` αναπτύσσει ένα **κοντέινερ**. Δεν υπάρχει `codeConfiguration`,
  επειδή η ανάπτυξη από πηγαίο κώδικα δεν υποστηρίζεται στο AKS.
- Η ανάπτυξη του μοντέλου είναι `gpt-5.1`, το πρότυπο του μαθήματος. Το επίσημο δείγμα της Microsoft χρησιμοποιεί
  `gpt-oss-120b` και αλλάζει τις βιβλιοθήκες πελάτη για αυτό· αυτό το δείγμα διατηρεί το ίδιο
  `FoundryChatClient` όπως και το υπόλοιπο μάθημα.

> **Σημείωση.** Ο λογαριασμός Foundry και το σύμπλεγμα AKS πρέπει να βρίσκονται στην **ίδια περιοχή** και στην ίδια
> συνδρομή. Ορίστε το `AZURE_LOCATION` στην περιοχή του συμπλέγματος.

---

## 7. Βήμα 4: Παροχή πόρων και ανάπτυξη

Εκτελέστε τα παρακάτω από το `lesson-8-hosted-agents-on-aks`. Δημιουργούν πόρους με χρέωση. Αντικαταστήστε τα
σύμβολα κράτησης θέσης με τις δικές σας τιμές και **μην τις συμπεριλάβετε ποτέ σε commit**; `azd` αποθηκεύει τις τιμές περιβάλλοντος σε έναν
φάκελο που εξαιρείται από το git `.azure/` .

**1. Ενεργοποιήστε την προεπισκόπηση στο κέλυφος όπου εκτελείται το `azd provision`:**

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_BYO_AKS = "true"
```

```bash
export AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true
```

**2. Δημιουργήστε ένα περιβάλλον και συνδέστε το με το σύμπλεγμά σας:**

```bash
azd env new <environment-name> --subscription "<subscription-id>" --location "<aks-region>"
azd env set AKS_RESOURCE_ID "<aks-resource-id>"
azd env set AZURE_RESOURCE_GROUP "<foundry-resource-group-name>"
```

**3. Παροχή πόρων Foundry (λογαριασμού, έργου, μοντέλου και σύνδεσης AKS), έπειτα αναπτύξτε τον agent:**

```bash
azd provision
azd deploy
azd ai agent show --output json
```

Συνεχίστε όταν το JSON περιλαμβάνει `instance_identity.principal_id`. Αυτή είναι η **ταυτότητα στιγμιοτύπου
του agent** από το Βήμα 2.

**4. Δώστε στον agent πρόσβαση στο μοντέλο.** Η επέκταση δεν εκχωρεί αυτόν τον ρόλο για λογαριασμό σας. Χρησιμοποιήστε
την **ταυτότητα στιγμιοτύπου** του agent, όχι την ταυτότητα φιλοξενίας ή φόρτου εργασίας, και περιορίστε την στον
λογαριασμό Foundry που φιλοξενεί την ανάπτυξη του μοντέλου:

```bash
az role assignment create \
  --assignee-object-id "<agent-instance-principal-id>" \
  --assignee-principal-type ServicePrincipal \
  --role "Cognitive Services OpenAI User" \
  --scope "<model-hosting-foundry-account-resource-id>"
```

**5. Ελέγξτε την ετοιμότητα και συνομιλήστε με τον agent:**

```bash
azd ai agent doctor
azd ai agent invoke --new-session "Remember the test word ORCHID. Reply with a brief acknowledgment."
azd ai agent invoke "What test word did I ask you to remember?"
azd ai agent invoke "Where are you running?"
```

Η δεύτερη απάντηση πρέπει να περιλαμβάνει `ORCHID`, πράγμα που δείχνει ότι η περίοδος λειτουργίας Foundry διατήρησε τη
συνομιλία. `azd ai agent doctor` δεν ελέγχει τις κλήσεις μοντέλου, επομένως η κλήση invoke είναι η πραγματική δοκιμή.
Μπορεί να χρειαστούν λίγα λεπτά για να εφαρμοστούν οι εκχωρήσεις ρόλων· αν η πρώτη κλήση αποτύχει με
σφάλμα εξουσιοδότησης, περιμένετε και δοκιμάστε ξανά.

---

## 8. Βήμα 5: Επαλήθευση και λειτουργία

Χρησιμοποιήστε **μόνο για ανάγνωση** εντολές για να δείτε πώς το Foundry τοποθέτησε τον agent σας. Το Foundry διαχειρίζεται αυτούς τους
πόρους, επομένως ελέγξτε τους χωρίς να τους αλλάξετε.

Τα τρία εργαλεία Kubernetes (`az aks get-credentials`, `kubelogin` και `kubectl`) πρέπει όλα να χρησιμοποιούν
το **ίδιο αρχείο kubeconfig**. Αυτό το μάθημα χρησιμοποιεί ένα ειδικό αρχείο, ώστε οι εντολές να μην μπορούν να αλλάξουν τα
περιβάλλοντα άλλων συμπλεγμάτων σας, και ορίζει το `KUBECONFIG` ώστε να το βρίσκουν όλα τα εργαλεία. Μια μεταβλητή περιβάλλοντος
ισχύει μόνο για το τρέχον κέλυφος, επομένως εκτελέστε όλες αυτές τις εντολές στην ίδια συνεδρία.

```powershell
New-Item -ItemType Directory -Path .azure -Force | Out-Null
$env:KUBECONFIG = Join-Path $PWD.Path '.azure/lesson-kubeconfig'
az aks get-credentials --subscription "<subscription-id>" --resource-group "<aks-resource-group>" --name "<aks-name>" --file $env:KUBECONFIG
kubelogin convert-kubeconfig -l azurecli
kubectl get namespaces
kubectl -n foundry-system get svc foundry-router
kubectl -n foundry-system get pods -l app.kubernetes.io/component=router
```

```bash
mkdir -p .azure
export KUBECONFIG="$PWD/.azure/lesson-kubeconfig"
az aks get-credentials --subscription "<subscription-id>" --resource-group "<aks-resource-group>" --name "<aks-name>" --file "$KUBECONFIG"
kubelogin convert-kubeconfig -l azurecli
kubectl get namespaces
kubectl -n foundry-system get svc foundry-router
kubectl -n foundry-system get pods -l app.kubernetes.io/component=router
```

Στη λίστα χώρων ονομάτων, αναζητήστε το `foundry-system` και τον χώρο ονομάτων του έργου σας. Η
`foundry-router` υπηρεσία πρέπει να έχει IP εξισορρόπησης φόρτου (όχι `<pending>`) και το pod της πρέπει να
είναι `Ready`. Ο φάκελος `.azure/` εξαιρείται από το git, επομένως το kubeconfig δεν θα συμπεριληφθεί ποτέ σε commit.

Διαβάστε τα ίδια τα αρχεία καταγραφής του agent μέσω του Foundry, χρησιμοποιώντας το αναγνωριστικό συνεδρίας που εμφανίζεται από το `invoke`:

```bash
azd ai agent monitor --session-id "<session-id>" --type system --tail 100
azd ai agent monitor --session-id "<session-id>" --type console --tail 100
```

Στο AKS, η παρατηρησιμότητα έχει δύο επίπεδα. Το Foundry καταγράφει **ίχνη κλήσεων στην πλευρά της υπηρεσίας** στον πόρο
Application Insights που είναι συνδεδεμένος με το έργο σας. **Εσείς** είστε υπεύθυνοι για την εύρυθμη λειτουργία των κόμβων, του
Kubernetes, του δικτύου, του μητρώου και του χώρου αποθήκευσης, καθώς και για κάθε συλλέκτη OpenTelemetry που εκτελείτε.

**Αντιμετώπιση προβλημάτων**

| Σύμπτωμα | Έλεγχος |
|---|---|
| `azd provision` ή η εγκατάσταση της επέκτασης λήγει λόγω χρονικού ορίου | Κανόνες εξερχόμενης κίνησης για την επέκταση AKS και τα τελικά σημεία του Microsoft Container Registry |
| `azd provision` αποτυγχάνει με σφάλμα δικαιωμάτων | Χρειάζεστε τον ρόλο Owner ή τους ρόλους Contributor και Role Based Access Control Administrator. Διαφορετικά, ζητήστε από έναν διαχειριστή να [προετοιμάσει τους πόρους με μη αυτόματο τρόπο](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources) |
| Η κλήση αποτυγχάνει με σφάλμα εξουσιοδότησης μοντέλου | Ο ρόλος εκχωρείται στην **ταυτότητα στιγμιοτύπου** του agent και περιορίζεται στον **λογαριασμό που φιλοξενεί το μοντέλο**; περιμένετε να εφαρμοστεί |
| Δεν υπάρχει ακόμη `instance_identity.principal_id` το | Η ανάπτυξη δεν έχει ολοκληρωθεί. Περιμένετε και, στη συνέχεια, εκτελέστε ξανά το `azd ai agent show --output json` και `azd ai agent doctor` |
| Το Foundry δεν μπορεί να φτάσει στο σύμπλεγμα | `foundry-router` έχει IP εξισορρόπησης φόρτου, ο εισερχόμενος κανόνας ταιριάζει με αυτήν και η περιοχή δεν περιλαμβάνεται στη λίστα γνωστών προβλημάτων |
| Η ρύθμιση AKS δεν αναγνωρίζεται από το `azd` | Ορίσατε το `AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true` στο **συγκεκριμένο** κέλυφος και η `microsoft.foundry` επέκτασή σας υποστηρίζει BYO AKS (το επίσημο δείγμα σημειώνει ότι το τυπικό πακέτο ενδέχεται να μην περιλαμβάνει ακόμη δυνατότητα προεπισκόπησης) |
| `kubectl` εμφανίζει λάθος σύμπλεγμα ή σας ζητά να συνδεθείτε | `KUBECONFIG` δείχνει στο αρχείο του μαθήματος **σε αυτό το κέλυφος**. Εκτελέστε το `kubectl config current-context`, και μετά εκτελέστε ξανά το `kubelogin convert-kubeconfig -l azurecli` πάλι |

Για πιο αναλυτική διάγνωση, ανατρέξτε στον επίσημο
[οδηγό αντιμετώπισης προβλημάτων](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
.

Για πύλες αξιολόγησης αιτημάτων ενσωμάτωσης, δοκιμές καπνού και σταδιακή προώθηση εκδόσεων agent, δείτε το
[Μάθημα 13: CI/CD για Agents](../lesson-13-agent-cicd/README.md).

Για πύλες αξιολόγησης αιτημάτων ενσωμάτωσης, δοκιμές καπνού και σταδιακή προώθηση εκδόσεων agent, δείτε το
[Μάθημα 13: CI/CD για Agents](../lesson-13-agent-cicd/README.md).

---

## 9. Εκκαθάριση

Οι κόμβοι AKS, το μητρώο, ο χώρος αποθήκευσης και η ανάπτυξη μοντέλου εξακολουθούν να κοστίζουν χρήματα μέχρι να τους διαγράψετε.
Όταν τελειώσετε, ακολουθήστε την εγκεκριμένη διαδικασία του οργανισμού σας, για παράδειγμα διαγράφοντας την
ομάδα πόρων που περιέχει τους πόρους Foundry:

```bash
az group delete --name <foundry-resource-group-name> --yes --no-wait
```

Διαγράψτε ξεχωριστά το σύμπλεγμα AKS αν το δημιουργήσατε για αυτό το μάθημα και αφαιρέστε το τοπικό
kubeconfig, ώστε να μην παραμείνουν διαπιστευτήρια συμπλέγματος. Μη διαγράψετε πόρους που δεν σας ανήκουν.

```powershell
Remove-Item .azure/lesson-kubeconfig -ErrorAction SilentlyContinue
Remove-Item Env:KUBECONFIG -ErrorAction SilentlyContinue
```

```bash
rm -f .azure/lesson-kubeconfig
unset KUBECONFIG
```

---

## Δοκιμή των τμημάτων εκτός σύνδεσης

Από τη ρίζα του αποθετηρίου:

```bash
python -m unittest -v tests.test_aks_hosting
```

Οι δοκιμές ελέγχουν κάθε απαίτηση προελέγχου (και ότι καθεμία μπορεί να αποτύχει), τόσο τις ιδιότητες του Azure CLI όσο και τις
ονομασίες ιδιοτήτων ARM REST, ότι η αναφορά δεν εμφανίζει ποτέ αναγνωριστικά πόρων, τις αμετάβλητες συνθήκες του manifest
(συνδέει το AKS, αναπτύσσει ένα κοντέινερ, χωρίς `codeConfiguration`), και ότι ο agent ξεκινά και απαντά
`/readiness` εντός διεργασίας. Το CI εκτελεί επίσης `azd ai agent doctor --local-only` στο manifest.

---

## Ασκήσεις πρακτικής

1. **Εντοπίστε το λάθος.** Αποθηκεύστε την έξοδο του `az aks show` για ένα δοκιμαστικό σύμπλεγμα και εκτελέστε τον προέλεγχο.
   Διορθώστε κάθε αποτυχημένο έλεγχο ή εξηγήστε γιατί δεν μπορείτε να τον αλλάξετε σε υπάρχον σύμπλεγμα.
2. **Επιλογή περιβάλλοντος φιλοξενίας.** Για (α) μια επίδειξη σε hackathon, (β) μια τράπεζα της οποίας η πολιτική απαιτεί όλος ο υπολογιστικός φόρτος να εκτελείται μέσα
   στο Kubernetes της δικής της συνδρομής, και (γ) μια ομάδα χωρίς εξειδίκευση στο Kubernetes, αποφασίστε μεταξύ
   της φιλοξενίας υπό διαχείριση Foundry και του δικού σας συμπλέγματος AKS και αιτιολογήστε την επιλογή σας.
3. **Ανάγνωση του manifest.** Στο `azure.yaml`, εντοπίστε τη γραμμή που καθορίζει πού εκτελείται ο agent. Τι
   συμβαίνει στο ίδιο `azure.yaml` αν το διαγράψετε;
4. **Αντιστοίχιση ταυτοτήτων.** Για κάθε βήμα (λήψη εικόνας, στιγμιότυπο συνεδρίας, κλήση μοντέλου, εγκατάσταση της επέκτασης
   Foundry), ονομάστε την ταυτότητα που το εκτελεί.
5. **Μετατροπή agent του Μαθήματος 4.** Τι πρέπει να αλλάξετε στο `azure.yaml` του Μαθήματος 4 για να αναπτύξετε
   τον agent του στο AKS και ποιες δυνατότητες του Μαθήματος 4 θα χάσετε;

---

## Πόροι

- [Φιλοξενούμενος agent στο δικό σας σύμπλεγμα AKS (προεπισκόπηση)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks)
- [Γρήγορη εκκίνηση: Ανάπτυξη φιλοξενούμενου agent στο AKS (προεπισκόπηση)](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-hosted-agent-own-aks)
- [Προαπαιτούμενα και απαιτήσεις AKS (προεπισκόπηση)](https://learn.microsoft.com/azure/foundry/agents/how-to/hosted-agent-own-aks-prerequisites)
- [Αρχιτεκτονική και πόροι (προεπισκόπηση)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
- [Διαθεσιμότητα και περιορισμοί δυνατοτήτων (προεπισκόπηση)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
- [Ρύθμιση κανόνων δικτύου και τείχους προστασίας για BYO-AKS (προεπισκόπηση)](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
- [Μη αυτόματη προετοιμασία πόρων για φιλοξενούμενους agents στο δικό σας σύμπλεγμα AKS](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources)
- [Αντιμετώπιση προβλημάτων φιλοξενούμενων agents στο δικό σας σύμπλεγμα AKS](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
- [Επίσημο δείγμα: foundry-hosted-agents-on-your-aks](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks)
- [Φιλοξενούμενοι agents στο Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [Τεκμηρίωση Azure Kubernetes Service](https://learn.microsoft.com/azure/aks/)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Αποποίηση ευθυνών**:
Αυτό το έγγραφο έχει μεταφραστεί χρησιμοποιώντας την υπηρεσία μετάφρασης με τεχνητή νοημοσύνη [Co-op Translator](https://github.com/Azure/co-op-translator). Ενώ επιδιώκουμε την ακρίβεια, παρακαλούμε να έχετε υπόψη ότι οι αυτοματοποιημένες μεταφράσεις ενδέχεται να περιέχουν λάθη ή ανακρίβειες. Το πρωτότυπο έγγραφο στη μητρική του γλώσσα πρέπει να θεωρείται η αυθεντική πηγή. Για κρίσιμες πληροφορίες, συνιστάται επαγγελματική ανθρώπινη μετάφραση. Δεν φέρουμε ευθύνη για τυχόν παρεξηγήσεις ή λανθασμένες ερμηνείες που προκύπτουν από τη χρήση αυτής της μετάφρασης.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->