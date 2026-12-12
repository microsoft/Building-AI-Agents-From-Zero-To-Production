# Μάθημα 8: Φιλοξενούμενοι πράκτορες στο δικό σας σύμπλεγμα AKS (Προεπισκόπηση)

Στο [Μάθημα 4](../lesson-4-agentdeployment/README.md) αναπτύξατε έναν φιλοξενούμενο πράκτορα και η Microsoft
Foundry τον εκτέλεσε για λογαριασμό σας. Στο [Μάθημα 5](../lesson-5-hosted-agents-production/README.md) μάθατε
πώς να τον διαχειρίζεστε. Για πολλές ομάδες, αυτό είναι το κατάλληλο σημείο για να σταματήσουν.

Ορισμένοι οργανισμοί έχουν μία ακόμη απαίτηση: **οι φόρτοι εργασίας των πρακτόρων πρέπει να εκτελούνται εντός του ορίου
Kubernetes που ήδη διαχειρίζονται**, με δική τους δικτύωση, πολιτικές, παρακολούθηση και
προγραμματισμό χωρητικότητας. Η δυνατότητα του Foundry για **φιλοξενούμενο πράκτορα στο δικό σας σύμπλεγμα AKS** γνωστή και ως
**φέρτε το δικό σας AKS (BYO AKS)**, έχει σχεδιαστεί για αυτήν την περίπτωση. Ο πράκτοράς σας εκτελείται σε ένα σύμπλεγμα
Azure Kubernetes Service (AKS) που σας ανήκει, και η **υπηρεσία Foundry Agent παραμένει το σημείο όπου
τον αναπτύσσετε, τον διαχειρίζεστε ως προς τις εκδόσεις και τον καλείτε**.

> **Προεπισκόπηση.** Η φιλοξενία πράκτορα στο δικό σας σύμπλεγμα AKS βρίσκεται σε **δημόσια προεπισκόπηση**. Ισχύουν οι
> [Συμπληρωματικοί Όροι Χρήσης για τις προεπισκοπήσεις του Microsoft Azure](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> το σύνολο δυνατοτήτων μπορεί να αλλάξει και το ίδιο το δείγμα της Microsoft περιγράφεται ως *όχι* ένα
> πρότυπο έτοιμο για παραγωγή. Χρειάζεται επίσης μια συνδρομή και περιοχή που έχουν ενεργοποιηθεί για την
> προεπισκόπηση. Οι κόμβοι AKS, η ανάπτυξη μοντέλου, το μητρώο κοντέινερ, ο χώρος αποθήκευσης και τα δεδομένα τηλεμετρίας έχουν όλα
> **χρεώσεις Azure**.

> **Τι έχει επικυρωθεί σε αυτό το αποθετήριο.** Το εργαλείο προελέγχου, ο ενδεικτικός πράκτορας, το
> μανιφέστο και οι δοκιμές αυτού του μαθήματος καλύπτονται από ελέγχους CI εκτός σύνδεσης, χωρίς λογαριασμό Azure.
> Η εικόνα κοντέινερ δημιουργήθηκε τοπικά: `/readiness` επέστρεψε HTTP 200 και ο έλεγχος εύρυθμης λειτουργίας Docker
> πέρασε. Η ροή εργασιών που φιλοξενείται στο GitHub δεν έχει εκτελεστεί ακόμη. Τα βήματα
> προμήθειας, ανάπτυξης και επαλήθευσης συμπλέγματος ακολουθούν το Microsoft Learn και το
> επίσημο δείγμα, αλλά αυτό το μάθημα δεν τα έχει **εκτελέσει από άκρη σε άκρη**: χρειάζονται συνδρομή με ενεργοποιημένη την προεπισκόπηση και
> χρεώσιμους κόμβους AKS. Ειδικότερα, η `gpt-5.1` ανάπτυξη με
> `FoundryChatClient` είναι επιλογή αυτού του μαθήματος· το επίσημο δείγμα χρησιμοποιεί `gpt-oss-120b`. Ελέγξτε το
> [άρθρο διαθεσιμότητας δυνατοτήτων](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
> για την τρέχουσα κατάσταση πριν βασίσετε τον σχεδιασμό σας σε μια δυνατότητα.

## Μαθησιακοί στόχοι

Στο τέλος αυτού του μαθήματος θα μπορείτε να:

- Αποφασίζετε πότε να φιλοξενείτε έναν πράκτορα στο **δικό σας σύμπλεγμα AKS** αντί για φιλοξενία που διαχειρίζεται το Foundry.
- Εξηγείτε **ποιος διαχειρίζεται τι** (το Foundry, εσείς και το Azure) και ποιες **ταυτότητες** εμπλέκονται.
- Καταγράφετε τους περιορισμούς της **προεπισκόπησης** που επηρεάζουν τον σχεδιασμό σας πριν ξεκινήσετε την υλοποίηση.
- **Ελέγχετε ένα σύμπλεγμα AKS** βάσει των τεκμηριωμένων απαιτήσεων με ένα εκτελέσιμο εργαλείο προελέγχου.
- Διαβάζετε ένα `azure.yaml` που συνδέει ένα έργο Foundry με ένα σύμπλεγμα και αναπτύσσει έναν **κοντέινερ**
  φιλοξενούμενο πράκτορα.
- Αναπτύσσετε, καλείτε και παρακολουθείτε τον πράκτορα και γνωρίζετε ποια μέρη πρέπει να παρακολουθείτε εσείς.

---

## Προαπαιτούμενα

1. Ολοκληρώσατε το [Μάθημα 4](../lesson-4-agentdeployment/README.md) (και γνωρίζετε τι είναι ένας φιλοξενούμενος πράκτορας)
   και διαβάσατε το [Μάθημα 5](../lesson-5-hosted-agents-production/README.md).
2. Μια συνδρομή Azure και περιοχή **ενεργοποιημένες για την προεπισκόπηση BYO AKS**. Για να επιτρέψετε στο Foundry να δημιουργήσει
   τις υποστηρικτικές ταυτότητες και εκχωρήσεις ρόλων, ο λογαριασμός σας χρειάζεται **Owner**, ή
   **Contributor** μαζί με **Role Based Access Control Administrator**, στη συνδρομή.
   Ένας διαχειριστής μπορεί να τα προεγκρίνει αυτά· ανατρέξτε στην ενότητα
   [μη αυτόματη προετοιμασία πόρων](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources).
3. Όριο για ανάπτυξη `gpt-5.1` Global Standard και για τη δεξαμενή κόμβων πράκτορα AKS.
4. Τοπικά εργαλεία: Azure CLI, **Azure Developer CLI (`azd`) 1.27.1 ή νεότερη έκδοση**, Python 3.13,
   `kubectl` και Azure `kubelogin`.
5. Οι επεκτάσεις που χρησιμοποιεί η προεπισκόπηση:

   ```bash
   az extension add --name aks-preview --upgrade
   az extension add --name application-insights --upgrade
   azd extension install microsoft.foundry --source azd
   ```

Για τα τμήματα αυτού του μαθήματος που εκτελούνται εκτός σύνδεσης (το εργαλείο προελέγχου και οι δοκιμές) χρειάζεστε μόνο τις
εξαρτήσεις του μαθήματος από τη ρίζα του αποθετηρίου (`python -m pip install -r requirements.txt`).

---

## 1. Γιατί να φιλοξενείτε πράκτορες στο δικό σας σύμπλεγμα AKS;

Σκεφτείτε το ως επιλογή **του πού βρίσκεται η υπολογιστική ισχύς**. Ο κώδικας του πράκτορα, το πρωτόκολλο Responses και
ο τρόπος κλήσης του πράκτορα παραμένουν ίδιοι. Αλλάζει μόνο ο κάτοχος των υποκείμενων μηχανημάτων.

| Επιλέξτε... | Πότε |
|---|---|
| **Φιλοξενία που διαχειρίζεται το Foundry** (Μαθήματα 4 και 5) | Θέλετε την ελάχιστη δυνατή λειτουργική επιβάρυνση. Η Microsoft εκτελεί την υποδομή φιλοξενίας. Αυτή είναι η προεπιλογή και διαθέτει τις περισσότερες δυνατότητες. |
| **Το δικό σας σύμπλεγμα AKS** (αυτό το μάθημα) | Η πολιτική απαιτεί την εκτέλεση φόρτων εργασίας εντός του ορίου Kubernetes σας· έχετε ήδη πρακτικές διακυβέρνησης AKS, δικτύωσης, παρακολούθησης και χωρητικότητας· ή χρειάζεστε δικτύωση, ταυτότητες, χώρο αποθήκευσης και μητρώο που διαχειρίζεται ο πελάτης για την υπολογιστική υποδομή του πράκτορα. |

Η ευθύνη είναι **κοινή**:

| Η Microsoft διαχειρίζεται | Εσείς διαχειρίζεστε |
|---|---|
| την υπηρεσία Foundry Agent και τα API της | Το σύμπλεγμα AKS, τις δεξαμενές κόμβων, τις εκδόσεις Kubernetes και τις εικόνες κόμβων |
| Την ανάπτυξη και ενημέρωση των στοιχείων Foundry που εγκαθίστανται στο σύμπλεγμά σας | Τα εικονικά δίκτυα, το DNS, τις διαδρομές, τα τείχη προστασίας και τα ιδιωτικά τελικά σημεία |
| Τον συντονισμό πρακτόρων και τη δρομολόγηση κλήσεων με έλεγχο ταυτότητας | Τις διαχειριζόμενες ταυτότητες, τις εκχωρήσεις ρόλων, τον χώρο αποθήκευσης και το Azure Container Registry |
| Την εύρυθμη λειτουργία της υπηρεσίας Foundry | Τον κώδικα πράκτορα, τις εικόνες κοντέινερ, τη χωρητικότητα συμπλέγματος και τη δική σας παρακολούθηση |

> **Βασικό σημείο:** Το BYO AKS μεταφέρει **τις λειτουργίες** σε εσάς. Αν κανείς στην ομάδα σας δεν θέλει να επιδιορθώνει τις
> εικόνες κόμβων και να προσαρμόζει το μέγεθος των δεξαμενών κόμβων, παραμείνετε στη φιλοξενία που διαχειρίζεται το Foundry.

---

## 2. Πώς λειτουργεί

Το Foundry παραμένει το **σημείο εισόδου της υπηρεσίας**. Ο πράκτορας εκτελείται ως φόρτος εργασίας Kubernetes σε μια
αποκλειστική, απομονωμένη δεξαμενή κόμβων στο σύμπλεγμά σας. Τα στοιχεία που εγκαθιστά το Foundry, (μια επέκταση AKS,)
μεταφράζουν τις αναπτύξεις πρακτόρων σε πόρους Kubernetes και δρομολογούν τα αιτήματα προς αυτούς.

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

Πέντε ταυτότητες διατηρούν διακριτές τις ευθύνες. Γνωρίζοντας ποια είναι ποια εξοικονομείτε ώρες
αποσφαλμάτωσης:

| Ταυτότητα | Σκοπός |
|---|---|
| **Εσείς (ο χειριστής)** | Δημιουργείτε τη ρύθμιση φιλοξενίας και αναπτύσσετε πράκτορες. Δεν χρησιμοποιείται από τον πράκτορα κατά την εκτέλεση. |
| **Διαχειριζόμενη ταυτότητα φιλοξενίας** | Το Foundry τη χρησιμοποιεί για να εγκαθιστά και να διαχειρίζεται τα στοιχεία Foundry στο σύμπλεγμά σας. |
| **Διαχειριζόμενη ταυτότητα φόρτου εργασίας** | Χρησιμοποιείται από τους φόρτους εργασίας πρακτόρων για πρόσβαση στον χώρο αποθήκευσης στιγμιότυπων συνεδριών. |
| **Ταυτότητα kubelet του AKS** | Πιστοποιεί τον κόμβο κατά την ανάκτηση της εικόνας πράκτορα από το Azure Container Registry. Το κοντέινερ του πράκτορα δεν ανακτά τη δική του εικόνα. |
| **Ταυτότητα στιγμιότυπου πράκτορα** | Η ταυτότητα του ίδιου του αναπτυγμένου πράκτορα. Χρειάζεται πρόσβαση στο **μοντέλο σας**. |

Οι συνεδρίες πρακτόρων αναστέλλονται και συνεχίζονται με αρχειοθέτηση του αρχικού καταλόγου κάθε συνεδρίας σε έναν
λογαριασμό αποθήκευσης **που σας ανήκει**. Η Microsoft διαχειρίζεται τα περιεχόμενά του, τα οποία μπορεί να αλλάξουν ή να διαγραφούν
χωρίς προειδοποίηση. Αντιμετωπίστε τα ως κατάσταση πλατφόρμας και όχι ως χώρο για δικά σας δεδομένα.

Διαβάστε το πλήρες [άρθρο αρχιτεκτονικής](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
για τις ροές δικτύου, το εσωτερικό TLS και τη διαχείριση πιστοποιητικών.

---

## 3. Ελέγξτε τους περιορισμούς πριν ξεκινήσετε την υλοποίηση

Πολλές δυνατότητες φιλοξενούμενων πρακτόρων λειτουργούν με τον ίδιο τρόπο και στις δύο επιλογές φιλοξενίας, αλλά όχι όλες. Σχεδιάστε
λαμβάνοντας υπόψη αυτές τις διαφορές (κατάσταση στην προεπισκόπηση του Δεκεμβρίου 2026· ελέγχετε ξανά πάντα το
[άρθρο διαθεσιμότητας δυνατοτήτων](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)).

**Δεν υποστηρίζεται στην προεπισκόπηση:**

- **Ανάπτυξη από πηγαίο κώδικα.** Το `azure.yaml` του Μαθήματος 4 `codeConfiguration`χρησιμοποιεί. Στο AKS
  πρέπει να παρέχετε μια **εικόνα κοντέινερ** αντί γι' αυτό, γι' αυτό αυτό το μάθημα έχει το δικό του
  [`Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile).
- Άμεση δημοσίευση στο Microsoft 365 Copilot και το Teams.
- Εντολές υπολογισμού συνεδριών και εκτεθειμένες θύρες συνεδριών.
- Διακυβέρνηση Azure Policy για εξερχόμενη κίνηση, στιγμιότυπα μνήμης εκκίνησης και ιδιωτικό κατάλογο δεξιοτήτων.
- Το **περιβάλλον εκτέλεσης Microsoft Copilot**. είναι περιβάλλον εκτέλεσης για πράκτορες προτροπών (βλ.
  [Μάθημα 5](../lesson-5-hosted-agents-production/README.md#2-hosted-agent-prompt-agent-or-copilot-harness)),
  οπότε δεν εφαρμόζεται εδώ.

**Διαθέσιμο, με διαφορές:**

- Οι ταυτόχρονες συνεδρίες εξαρτώνται από **τη χωρητικότητα της δεξαμενής κόμβων σας**, και όχι από σταθερό όριο πλατφόρμας.
- Η πολιτική εξερχόμενης κίνησης δικτύου είναι διαθέσιμη, εκτός από κεφαλίδες που βασίζονται σε μυστικά.
- Το Terraform λειτουργεί ως **αυτόνομο** Terraform, αλλά όχι μέσω `azd`.
- Μητρώα τρίτων (JFrog, Harbor) λειτουργούν μέσω ενός παρόχου διαπιστευτηρίων Kubernetes που
  εγκαθιστάτε στους κόμβους.

**Γνωστό πρόβλημα:** στις περιοχές Japan West, Poland Central, Switzerland West, UK West και West Central US,
η κίνηση από το Foundry προς το σύμπλεγμά σας χρησιμοποιεί το **δημόσιο** δίκτυο, ακόμη και με προσαρμοσμένο εικονικό
δίκτυο.

---

## 4. Βήμα 1: Ελέγξτε το σύμπλεγμα

Ένα σύμπλεγμα που είναι σχεδόν σωστό αποτυγχάνει αργά και με καθυστέρηση. Η προεπισκόπηση απαιτεί συγκεκριμένες ρυθμίσεις, γι' αυτό
ελέγξτε τις πρώτα. Αυτό το μάθημα περιλαμβάνει [`aks_preflight.py`](../../../lesson-8-hosted-agents-on-aks/aks_preflight.py)ένα μικρό εργαλείο που
διαβάζει την έξοδο του `az aks show` και αναφέρει κάθε τεκμηριωμένη απαίτηση ως **PASS**, **FAIL**
ή **WARN**.

| Περιοχή | Απαίτηση |
|---|---|
| Σύμπλεγμα | AKS **Standard** (και όχι Automatic)Kubernetes **1.31 ή μεταγενέστερη έκδοση**, διαχειριζόμενη ταυτότητα (και όχι κύρια υπηρεσίας) |
| Δικτύωση | **Azure CNI Overlay** ή **Azure CNI Pod Subnet**, με **πολιτική δικτύου** ενεργοποιημένη (Τα kubenet και Azure CNI Node Subnet αποτυγχάνουν) |
| Ταυτότητα | **εκδότης OIDC** και **Workload Identity** ενεργοποιημένα |
| Δεξαμενή πρακτόρων | Μια αποκλειστική **User** δεξαμενή στο **Azure Linux** με **`KataVmIsolation`**, τουλάχιστον έναν κόμβο, εικόνα κόμβου `AKSAzureLinux-V3katagen2-202608.14.0` ή μεταγενέστερη έκδοση και ετικέτα `agents.ai.azure.com/sandbox-node=true` |
| Κατάσταση | Το σύμπλεγμα **και** η δεξαμενή πρακτόρων αναφέρουν και τα δύο `Succeeded` |
| Περιοχή | Το σύμπλεγμα βρίσκεται στην **ίδια περιοχή** με τον λογαριασμό Foundry, στην ίδια συνδρομή |

Εκτελέστε το στο σύμπλεγμά σας (μόνο για ανάγνωση, καλεί μόνο `az aks show`):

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

Ο κωδικός εξόδου είναι `0` όταν δεν υπάρχουν αποτυχίες, `1` όταν αποτυγχάνει μια απαίτηση και `2` όταν δεν είναι δυνατή η ανάγνωση του συμπλέγματος,
ώστε να μπορείτε να το χρησιμοποιήσετε σε μια διοχέτευση. Δεν εκτυπώνει ποτέ αναγνωριστικά συνδρομών ή πόρων.

> **Ένα επιτυχές αποτέλεσμα είναι απαραίτητο, αλλά όχι επαρκές.** Το εργαλείο δεν ελέγχει τη δικτύωση και τους
> κανόνες τείχους προστασίας, τα δικαιώματα, το όριο ή την ενεργοποίηση της προεπισκόπησης.

Δεν έχετε συμβατό σύμπλεγμα; Το επίσημο αποθετήριο δειγμάτων,
[`Azure-Samples/foundry-hosted-agents-on-your-aks`](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks),
περιλαμβάνει ένα `provision_aks` σενάριο που δημιουργεί ένα (Azure CNI Overlay, OIDC, Workload Identity
και μια δεξαμενή sandbox Kata). Εκτελέστε το μία φορά χωρίς `-Apply` για να ελέγξετε πρώτα το σχέδιο και, στη συνέχεια, εκτελέστε
τον προέλεγχο στο αποτέλεσμα.

---

## 5. Βήμα 2: Σχεδιάστε τη δικτύωση και τα δικαιώματα

Το Foundry πρέπει να μπορεί να επικοινωνεί με το σύμπλεγμά σας και οι πράκτορές σας με τις εξαρτήσεις τους. Εξετάστε τους
[κανόνες δικτύωσης και τείχους προστασίας](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
**προτού** προμηθεύσετε πόρους. Τα σημεία που έχουν συνήθως τη μεγαλύτερη σημασία:

- **Εισερχόμενη κίνηση.** Το Foundry επικοινωνεί με την `foundry-router` υπηρεσία στο σύμπλεγμα. Με ιδιωτική
  δικτύωση, επιτρέψτε TCP 443 από το εκχωρημένο υποδίκτυο του Foundry (ένα `/27` υποδίκτυο ίσο ή μεγαλύτερο
  που έχει εκχωρηθεί `Microsoft.App/environments`) στον εσωτερικό εξισορροπητή φόρτου του. Αν ο λογαριασμός Foundry
  δεν χρησιμοποιεί εισαγωγή ιδιωτικού εικονικού δικτύου (και στις παρακάτω περιοχές με γνωστό πρόβλημα,),
  το Foundry χρησιμοποιεί **δημόσιο** εξισορροπητή φόρτου αντί γι' αυτό: επιτρέψτε TCP 443 προς τη διεύθυνση IP του από την
  `AzureMachineLearning` ετικέτα υπηρεσίας (`AzureCloud` στις East US 2 και Sweden Central)και μην
  τοποθετείτε διακομιστή μεσολάβησης ή τείχος προστασίας εφαρμογών web που τερματίζει το TLS μπροστά του.
- **Εξερχόμενη κίνηση.** Επιτρέψτε την επέκταση AKS, το Microsoft Container Registry, το Microsoft Entra ID,
  το μητρώο σας, τον χώρο αποθήκευσης στιγμιότυπων συνεδριών, τα δεδομένα τηλεμετρίας και τα τελικά σημεία Foundry. Μην εφαρμόζετε
  επιθεώρηση TLS στο επίπεδο ελέγχου AKS, στο Microsoft Container Registry ή στη σύνδεση Entra.
- **Ο αποκλεισμός αυτών των τελικών σημείων μπορεί να προκαλέσει χρονικά όρια κατά την προμήθεια ή την ενημέρωση της επέκτασης**, οπότε ένα
  κολλημένο `azd provision` συχνά υποδηλώνει πρόβλημα τείχους προστασίας.

---

## 6. Βήμα 3: Διαβάστε τον πράκτορα και το μανιφέστο

Το δείγμα είναι σκόπιμα μικρό, ώστε **η φιλοξενία** να είναι το αντικείμενο του μαθήματος και όχι ο πράκτορας.

**[`agent/main.py`](../../../lesson-8-hosted-agents-on-aks/agent/main.py)** είναι ένας συνηθισμένος πράκτορας Microsoft Agent Framework που εξυπηρετείται από
`ResponsesHostServer`ακριβώς όπως στο Μάθημα 4. Η μόνη προσθήκη είναι ένα εργαλείο,
`describe_runtime`που αναφέρει στοιχεία σχετικά με τη διεργασία που απαντά, όπως (όνομα κεντρικού υπολογιστή, έκδοση Python
και αν υπάρχουν μεταβλητές υπηρεσίας Kubernetes). Οι οδηγίες ζητούν από το μοντέλο να αναφέρει
μόνο όσα επιστρέφει το εργαλείο, επομένως ο agent δεν *ισχυρίζεται* ότι εκτελείται στο AKS χωρίς αποδεικτικά στοιχεία.

**[`agent/Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile)** δημιουργεί την εικόνα. Μια εικόνα hosted-agent πρέπει να ακούει
στη θύρα **8088** και να απαντά `/readiness`, όπως κάνει αυτή του Μαθήματος 4.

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

- `agentHosting.clusterResourceId` καθορίζει `azd` σε ποιο σύμπλεγμα θα συνδεθεί το έργο Foundry.
  Χωρίς αυτό, το `azd` δεν δημιουργεί αυτήν τη σύνδεση. (Αν δημιουργήσετε τον πόρο Foundry στην
  πύλη Azure και επιλέξετε **Συνδεδεμένο σύμπλεγμα AKS**, η πύλη δημιουργεί τη σύνδεση και μπορείτε να
  αφαιρέσετε αυτό το τμήμα.)
- `docker` με το `remoteBuild: true` αναπτύσσει ένα **κοντέινερ**. Δεν υπάρχει `codeConfiguration`,
  επειδή η ανάπτυξη από τον πηγαίο κώδικα δεν υποστηρίζεται στο AKS.
- Η ανάπτυξη μοντέλου είναι `gpt-5.1`, το πρότυπο του μαθήματος. Το επίσημο δείγμα της Microsoft χρησιμοποιεί
  `gpt-oss-120b` και αλλάζει βιβλιοθήκες πελάτη για αυτό· αυτό το δείγμα χρησιμοποιεί το ίδιο
  `FoundryChatClient` όπως και το υπόλοιπο μάθημα.

> **Σημείωση.** Ο λογαριασμός Foundry και το σύμπλεγμα AKS πρέπει να βρίσκονται στην **ίδια περιοχή** και στην ίδια
> συνδρομή. Ορίστε το `AZURE_LOCATION` στην περιοχή του συμπλέγματος.

---

## 7. Βήμα 4: Προμήθεια και ανάπτυξη

Εκτελέστε τα παρακάτω από το `lesson-8-hosted-agents-on-aks`. Δημιουργούν πόρους με χρέωση. Αντικαταστήστε τα
σύμβολα κράτησης θέσης με τις δικές σας τιμές και **μην τα υποβάλετε ποτέ σε commit**; `azd` αποθηκεύει τις τιμές περιβάλλοντος σε έναν
φάκελο που εξαιρείται από το git `.azure/` .

**1. Ενεργοποιήστε την προεπισκόπηση στο κέλυφος που εκτελεί `azd provision`:**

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

**3. Προμηθεύστε το Foundry (λογαριασμό, έργο, μοντέλο και σύνδεση AKS), και κατόπιν αναπτύξτε τον agent:**

```bash
azd provision
azd deploy
azd ai agent show --output json
```

Συνεχίστε όταν το JSON περιέχει `instance_identity.principal_id`. Αυτή είναι η **ταυτότητα στιγμιότυπου
του agent** από το Βήμα 2.

**4. Δώστε στον agent πρόσβαση στο μοντέλο.** Η επέκταση δεν εκχωρεί αυτόν τον ρόλο για λογαριασμό σας. Χρησιμοποιήστε
την **κύρια ταυτότητα** του στιγμιότυπου agent, όχι την ταυτότητα φιλοξενίας ή φόρτου εργασίας, και ορίστε ως εύρος τον
λογαριασμό Foundry που φιλοξενεί την ανάπτυξη μοντέλου:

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

Η δεύτερη απάντηση πρέπει να περιλαμβάνει `ORCHID`, γεγονός που δείχνει ότι η συνεδρία Foundry διατήρησε τη
συνομιλία. `azd ai agent doctor` δεν ελέγχει τις κλήσεις μοντέλου, επομένως η κλήση invoke είναι η πραγματική δοκιμή.
Η διάδοση των εκχωρήσεων ρόλων μπορεί να διαρκέσει λίγα λεπτά· αν η πρώτη κλήση αποτύχει με
σφάλμα εξουσιοδότησης, περιμένετε και δοκιμάστε ξανά.

---

## 8. Βήμα 5: Επαλήθευση και λειτουργία

Χρησιμοποιήστε **μόνο για ανάγνωση** εντολές για να δείτε πώς το Foundry τοποθέτησε τον agent σας. Το Foundry διαχειρίζεται αυτούς τους
πόρους, επομένως εξετάστε τους, αλλά μην τους αλλάξετε.

Τα τρία εργαλεία Kubernetes (`az aks get-credentials`, `kubelogin` και `kubectl`) πρέπει όλα να χρησιμοποιούν
το **ίδιο αρχείο kubeconfig**. Αυτό το μάθημα χρησιμοποιεί ένα αποκλειστικό αρχείο, ώστε οι εντολές να μην μπορούν να αλλάξουν τα
περιβάλλοντα άλλων συμπλεγμάτων σας, και ορίζει το `KUBECONFIG` ώστε να το εντοπίζουν όλα τα εργαλεία. Μια μεταβλητή περιβάλλοντος
διαρκεί μόνο για το τρέχον κέλυφος, επομένως εκτελέστε όλες αυτές τις εντολές στην ίδια συνεδρία.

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

Στη λίστα χώρων ονομάτων, αναζητήστε το `foundry-system` και τον χώρο ονομάτων του έργου σας. Η υπηρεσία
`foundry-router` πρέπει να έχει IP εξισορροπητή φόρτου (όχι `<pending>`) και το pod της πρέπει να
είναι `Ready`. Ο φάκελος `.azure/` εξαιρείται από το git, επομένως το kubeconfig δεν καταλήγει ποτέ σε commit.

Διαβάστε τα αρχεία καταγραφής του ίδιου του agent μέσω του Foundry, χρησιμοποιώντας το αναγνωριστικό συνεδρίας που εμφανίζει το `invoke`:

```bash
azd ai agent monitor --session-id "<session-id>" --type system --tail 100
azd ai agent monitor --session-id "<session-id>" --type console --tail 100
```

Στο AKS, η παρατηρησιμότητα έχει δύο επίπεδα. Το Foundry καταγράφει **ίχνη κλήσεων από την πλευρά της υπηρεσίας** στον πόρο
Application Insights που είναι συνδεδεμένος με το έργο σας. **Εσείς** είστε υπεύθυνοι για την εύρυθμη λειτουργία των κόμβων, του
Kubernetes, του δικτύου, του μητρώου και του χώρου αποθήκευσης, καθώς και για οποιονδήποτε συλλέκτη OpenTelemetry εκτελείτε.

**Αντιμετώπιση προβλημάτων**

| Σύμπτωμα | Έλεγχος |
|---|---|
| `azd provision` η εγκατάσταση ή η λειτουργία του χρονικού ορίου της επέκτασης | Κανόνες εξερχόμενης κίνησης για την επέκταση AKS και τα τελικά σημεία του Microsoft Container Registry |
| `azd provision` αποτυγχάνει με σφάλμα δικαιωμάτων | Χρειάζεστε Owner ή Contributor μαζί με Role Based Access Control Administrator. Διαφορετικά, ζητήστε από έναν διαχειριστή να [προετοιμάσει τους πόρους με μη αυτόματο τρόπο](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources) |
| Η κλήση invoke αποτυγχάνει με σφάλμα εξουσιοδότησης μοντέλου | Ο ρόλος έχει εκχωρηθεί στην **κύρια ταυτότητα** του στιγμιότυπου agent και το εύρος του είναι ο **λογαριασμός φιλοξενίας του μοντέλου**; περιμένετε να ολοκληρωθεί η διάδοση |
| Δεν υπάρχει ακόμη `instance_identity.principal_id` το | Η ανάπτυξη δεν έχει ολοκληρωθεί. Περιμένετε και, στη συνέχεια, εκτελέστε ξανά το `azd ai agent show --output json` και το `azd ai agent doctor` |
| Το Foundry δεν μπορεί να επικοινωνήσει με το σύμπλεγμα | `foundry-router` έχει IP εξισορροπητή φόρτου, ο εισερχόμενος κανόνας αντιστοιχεί σε αυτό και η περιοχή δεν βρίσκεται στη λίστα γνωστών προβλημάτων |
| Η ρύθμιση AKS δεν αναγνωρίζεται από το `azd` | Ορίσατε το `AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true` στο **συγκεκριμένο** κέλυφος και η `microsoft.foundry` επέκτασή σας υποστηρίζει BYO AKS (η επίσημη σημείωση του δείγματος αναφέρει ότι το τυπικό πακέτο ενδέχεται να μην περιλαμβάνει ακόμη δυνατότητα προεπισκόπησης) |
| `kubectl` εμφανίζει λάθος σύμπλεγμα ή ζητά να συνδεθείτε | `KUBECONFIG` δείχνει στο αρχείο του μαθήματος **σε αυτό το κέλυφος**. Εκτελέστε το `kubectl config current-context`, και μετά εκτελέστε το `kubelogin convert-kubeconfig -l azurecli` ξανά |

Δείτε τον επίσημο
[οδηγό αντιμετώπισης προβλημάτων](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
για πιο λεπτομερή διαγνωστικά.

Για πύλες αξιολόγησης αιτημάτων ενσωμάτωσης, δοκιμές smoke και σταδιακή προώθηση εκδόσεων agent, δείτε το
[Μάθημα 13: CI/CD για Agents](../lesson-13-agent-cicd/README.md).

Για πύλες αξιολόγησης αιτημάτων ενσωμάτωσης, δοκιμές smoke και σταδιακή προώθηση εκδόσεων agent, δείτε το
[Μάθημα 13: CI/CD για Agents](../lesson-13-agent-cicd/README.md).

---

## 9. Καθαρισμός

Οι κόμβοι AKS, το μητρώο, ο χώρος αποθήκευσης και η ανάπτυξη μοντέλου συνεχίζουν να επιβαρύνουν το κόστος μέχρι να τους διαγράψετε.
Όταν ολοκληρώσετε, ακολουθήστε την εγκεκριμένη διαδικασία του οργανισμού σας, για παράδειγμα διαγράφοντας την
ομάδα πόρων που περιέχει τους πόρους Foundry:

```bash
az group delete --name <foundry-resource-group-name> --yes --no-wait
```

Διαγράψτε ξεχωριστά το σύμπλεγμα AKS, αν το δημιουργήσατε για αυτό το μάθημα, και αφαιρέστε το τοπικό
kubeconfig, ώστε να μην απομείνουν διαπιστευτήρια συμπλέγματος. Μη διαγράφετε πόρους που δεν σας ανήκουν.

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

Οι δοκιμές ελέγχουν κάθε απαίτηση προελέγχου (και ότι καθεμία μπορεί να αποτύχει), τόσο για το Azure CLI όσο και για τις
ορθογραφίες ιδιοτήτων ARM REST, ότι η αναφορά δεν εμφανίζει ποτέ αναγνωριστικά πόρων, τις αμετάβλητες ιδιότητες του manifest
(συνδέει το AKS, αναπτύσσει ένα κοντέινερ, χωρίς `codeConfiguration`), και ότι ο agent ξεκινά και απαντά
`/readiness` εντός της διεργασίας. Το CI εκτελεί επίσης `azd ai agent doctor --local-only` στο manifest.

---

## Πρακτικές ασκήσεις

1. **Εντοπίστε το λάθος.** Αποθηκεύστε την έξοδο του `az aks show` για ένα δοκιμαστικό σύμπλεγμα και εκτελέστε τον προέλεγχο.
   Διορθώστε κάθε έλεγχο που αποτυγχάνει ή εξηγήστε γιατί δεν μπορείτε να τον αλλάξετε σε υπάρχον σύμπλεγμα.
2. **Επιλέξτε περιβάλλον φιλοξενίας.** Για (ένα) μια επίδειξη σε hackathon, (ένα) μια τράπεζα της οποίας η πολιτική απαιτεί όλος ο υπολογιστικός φόρτος να εκτελείται μέσα στο
   δικό της Kubernetes στη συνδρομή της, και (μια) μια ομάδα χωρίς εξειδίκευση στο Kubernetes, αποφασίστε μεταξύ
   της φιλοξενίας που διαχειρίζεται το Foundry και του δικού σας συμπλέγματος AKS και αιτιολογήστε την επιλογή σας.
3. **Μελετήστε το manifest.** Στο `azure.yaml`, εντοπίστε τη γραμμή που καθορίζει πού εκτελείται ο agent. Τι
   συμβαίνει στο ίδιο `azure.yaml` αν το διαγράψετε;
4. **Αντιστοιχίστε τις ταυτότητες.** Για κάθε βήμα (ανάκτηση εικόνας, στιγμιότυπο συνεδρίας, κλήση μοντέλου, εγκατάσταση της επέκτασης
   Foundry), ονομάστε την ταυτότητα που το εκτελεί.
5. **Μετατρέψτε έναν agent του Μαθήματος 4.** Τι πρέπει να αλλάξετε στο `azure.yaml` του Μαθήματος 4 για να αναπτύξετε
   τον agent του στο AKS και ποιες δυνατότητες του Μαθήματος 4 θα χάσετε;

---

## Πόροι

- [Hosted agent στο δικό σας σύμπλεγμα AKS (προεπισκόπηση)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks)
- [Γρήγορη εκκίνηση: Ανάπτυξη hosted agent στο AKS (προεπισκόπηση)](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-hosted-agent-own-aks)
- [Προαπαιτούμενα και απαιτήσεις AKS (προεπισκόπηση)](https://learn.microsoft.com/azure/foundry/agents/how-to/hosted-agent-own-aks-prerequisites)
- [Αρχιτεκτονική και πόροι (προεπισκόπηση)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
- [Διαθεσιμότητα και περιορισμοί δυνατοτήτων (προεπισκόπηση)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
- [Ρύθμιση κανόνων δικτύου και τείχους προστασίας για BYO-AKS (προεπισκόπηση)](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
- [Μη αυτόματη προετοιμασία πόρων για hosted agents στο δικό σας σύμπλεγμα AKS](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources)
- [Αντιμετώπιση προβλημάτων hosted agents στο δικό σας σύμπλεγμα AKS](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
- [Επίσημο δείγμα: foundry-hosted-agents-on-your-aks](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks)
- [Hosted agents στο Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [Τεκμηρίωση Azure Kubernetes Service](https://learn.microsoft.com/azure/aks/)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Αποποίηση ευθυνών**:
Αυτό το έγγραφο έχει μεταφραστεί χρησιμοποιώντας την υπηρεσία μετάφρασης με τεχνητή νοημοσύνη [Co-op Translator](https://github.com/Azure/co-op-translator). Ενώ επιδιώκουμε την ακρίβεια, παρακαλούμε να έχετε υπόψη ότι οι αυτοματοποιημένες μεταφράσεις ενδέχεται να περιέχουν λάθη ή ανακρίβειες. Το πρωτότυπο έγγραφο στη μητρική του γλώσσα πρέπει να θεωρείται η αυθεντική πηγή. Για κρίσιμες πληροφορίες, συνιστάται επαγγελματική ανθρώπινη μετάφραση. Δεν φέρουμε ευθύνη για τυχόν παρεξηγήσεις ή λανθασμένες ερμηνείες που προκύπτουν από τη χρήση αυτής της μετάφρασης.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->