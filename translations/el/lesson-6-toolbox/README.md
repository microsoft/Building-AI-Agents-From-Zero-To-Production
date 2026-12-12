# Μάθημα 6: Microsoft Toolbox — Εργαλεία με διακυβέρνηση για agents

Από το [Μάθημα 5](../lesson-5-hosted-agents-production/README.md) ο hosted agent σας εκτελείται σε
παραγωγή με την αποθήκευση και τη διακυβέρνηση που χρειάζεται ο οργανισμός σας. Αλλά θυμηθείτε τον agent του
Μαθήματος 4: κάθε εργαλείο ήταν **καθορισμένο στον κώδικα** στο `main.py` — τη διεύθυνση URL του Microsoft Learn MCP, το
διανυσματικό κατάστημα αναζήτησης αρχείων και ούτω καθεξής. Αυτό λειτουργεί για έναν agent. Δεν **κλιμακώνεται** σε έναν
οργανισμό με δεκάδες agents και ομάδες.

Σε αυτό το μάθημα παρουσιάζεται το **Microsoft Toolbox**: ο τρόπος με τον οποίο το Foundry σάς επιτρέπει να ορίζετε ένα επιμελημένο σύνολο από
εργαλεία **μία φορά,**, να τα διαχειρίζεστε **κεντρικά**, και να τα διαθέτετε σε κάθε agent μέσω ενός **ενιαίου,
διαχειριζόμενου endpoint**. Η υπηρεσία [Toolbox είναι γενικά διαθέσιμη](https://devblogs.microsoft.com/foundry/whats-new-in-microsoft-foundry-july-august-2026/);
τα μεμονωμένα εργαλεία και οι ενσωματώσεις πελατών ενδέχεται να έχουν διαφορετική κατάσταση κυκλοφορίας.

## Μαθησιακοί στόχοι

Στο τέλος αυτού του μαθήματος θα μπορείτε να:

- Εξηγείτε το πρόβλημα της ανεξέλεγκτης εξάπλωσης εργαλείων που επιλύει το Toolbox.
- Περιγράφετε πώς δημιουργούνται, εντοπίζονται, χρησιμοποιούνται και διακυβερνώνται τα εργαλεία του toolbox.
- **Δημιουργείτε** μια έκδοση toolbox με το Foundry SDK.
- **Χρησιμοποιείτε** ένα toolbox από έναν τοπικό agent του Microsoft Agent Framework μέσω ενός endpoint MCP.
- Αξιοποιείτε **τη διαχείριση εκδόσεων** για να διαθέτετε αλλαγές στα εργαλεία χωρίς αλλαγές στον κώδικα του agent ή επανααναπτύξεις.
- Εφαρμόζετε **τη διακυβέρνηση**: RBAC, εισαγωγή διαπιστευτηρίων και πολιτικές (RAI) .

---

## Προαπαιτούμενα

1. Ολοκληρώσατε το [Μάθημα 4](../lesson-4-agentdeployment/README.md) και ιδανικά το
   [Μάθημα 5](../lesson-5-hosted-agents-production/README.md).
2. Ένα **έργο Microsoft Foundry** με δικαίωμα δημιουργίας και διαχείρισης πόρων toolbox.
3. **Azure CLI** με έλεγχο ταυτότητας: `az login`. Το δείγμα ζητά διακριτικά για το
   `https://ai.azure.com/.default` χρησιμοποιώντας την ταυτότητα προγραμματιστή σας.
4. **Python 3.12+** με εγκατεστημένες τις εξαρτήσεις του μαθήματος (`python -m pip install -r requirements.txt`
   από τον ριζικό κατάλογο του αποθετηρίου).
5. Μια ανάπτυξη μοντέλου (για παράδειγμα `gpt-5.1`). Στη ρίζα `.env`, ορίστε το `FOUNDRY_PROJECT_ENDPOINT`
   στη διεύθυνση endpoint του έργου σας και το `FOUNDRY_MODEL` στο **όνομα της ανάπτυξης**.

---

## 1. Το πρόβλημα: ανεξέλεγκτη εξάπλωση εργαλείων

Ένας agent μπορεί να εξαρτάται από πολλά εργαλεία — API REST, διακομιστές MCP, συνδέσεις και ροές — καθένα
με το δικό του μοντέλο ελέγχου ταυτότητας και ομάδα υπεύθυνη για αυτό. Καθώς επεκτείνεστε σε έναν οργανισμό:

- Οι ομάδες **υλοποιούν ξανά τα ίδια εργαλεία** ανεξάρτητα.
- **Τα διαπιστευτήρια αντιγράφονται** σε agents και αποθετήρια.
- **Η διακυβέρνηση γίνεται ασυνεπής** — κάθε agent εφαρμόζει (ή παραβλέπει) την πολιτική από μόνος του.
- Υπάρχει **ελάχιστη ορατότητα** ως προς τα διαθέσιμα εργαλεία ή το ποιος τα χρησιμοποιεί.

Οι προγραμματιστές καθυστερούν — όχι επειδή τα μοντέλα δεν είναι ικανά, αλλά επειδή **η ενσωμάτωση εργαλείων γίνεται
το σημείο συμφόρησης**.

```mermaid
flowchart LR
    subgraph BEFORE["❌ Without Toolbox"]
        A1[Agent A] --> W1[Web API + creds]
        A1 --> M1[MCP server + creds]
        A2[Agent B] --> W2[Web API + creds again]
        A2 --> S1[AI Search + creds]
        A3[Agent C] --> M2[MCP server + creds again]
    end

    subgraph AFTER["✅ With Toolbox"]
        B1[Agent A] --> TB
        B2[Agent B] --> TB
        B3[Agent C] --> TB
        TB["Toolbox<br/>(single MCP endpoint)"] --> T1[Web Search]
        TB --> T2[MCP server]
        TB --> T3[Azure AI Search]
        TB -.governed by default.-> G[(Credentials · Policy · Observability)]
    end
```

Οι επιχειρήσεις διαθέτουν ήδη την υποδομή — πύλες, θησαυροφυλάκια διαπιστευτηρίων, πολιτικές, παρατηρησιμότητα.
Αυτό που έλειπε ήταν μια εμπειρία προγραμματιστή που να τη συσκευάζει σε κάτι **επαναχρησιμοποιήσιμο,
εντοπίσιμο και με διακυβέρνηση από προεπιλογή**. Αυτό προσφέρει το Toolbox.

---

## 2. Τι είναι ένα Toolbox

Ένα **Toolbox** είναι ένας **διαχειριζόμενος πόρος του Foundry**. Ορίζετε μία φορά ένα επιμελημένο σύνολο εργαλείων και τα διαχειρίζεστε
κεντρικά στο Foundry, διαθέτοντάς τα μέσω **ενός ενιαίου endpoint συμβατού με MCP** το οποίο μπορεί να χρησιμοποιήσει οποιοσδήποτε
agent. Κατά τον χρόνο εκτέλεσης, η πλατφόρμα χειρίζεται **την εισαγωγή διαπιστευτηρίων, την ανανέωση διακριτικών και
την επιβολή εταιρικών πολιτικών**.

Επειδή ένα toolbox είναι διαχειριζόμενος πόρος, μπορείτε να προσθέτετε, να καταργείτε ή να αναδιαμορφώνετε εργαλεία **χωρίς
να αλλάξετε τον κώδικα του agent σας** — ο agent συνδέεται πάντα στο ίδιο endpoint.

Η [επισκόπηση του Toolbox](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/toolbox-overview)
περιγράφει τέσσερις τρόπους εργασίας με εργαλεία:

| Πυλώνας | Τι επιτρέπει |
|--------|-----------------|
| **Δημιουργία** | Επιλογή εργαλείων, διαμόρφωση των συνδέσεών τους και δημοσίευση μιας έκδοσης. |
| **Εντοπισμός** | Χρήση αναζήτησης εργαλείων για την εύρεση σχετικών εργαλείων, χωρίς να παρατίθεται κάθε ορισμός σε κάθε αίτημα μοντέλου. |
| **Χρήση** | Σύνδεση ενός agent σε ένα endpoint συμβατό με MCP για τον εντοπισμό και την κλήση εργαλείων. |
| **Διακυβέρνηση** | Κεντρική διαχείριση πρόσβασης, πολιτικών και προώθησης εκδόσεων. |

Η επιφάνεια χρήσης είναι **ανοιχτή:**: κάθε περιβάλλον εκτέλεσης ή πρόγραμμα-πελάτης συμβατό με MCP μπορεί να χρησιμοποιήσει ένα toolbox —
Microsoft Agent Framework, LangGraph, GitHub Copilot, Claude Code, Microsoft Copilot Studio ή
προσαρμοσμένος κώδικας.

Τα toolbox είναι κοινόχρηστα μεταξύ τύπων agent και δεν προορίζονται αποκλειστικά για hosted agents.
Ένας prompt agent που χρησιμοποιεί το harness του Microsoft Copilot **(σε προεπισκόπηση)** μπορεί να καλέσει ένα toolbox, αλλά η δική του
ταυτότητα παρουσίας χρειάζεται τον ρόλο **Foundry User** στο έργο, ανεξάρτητα από τον ρόλο του χρήστη σας.
Αναθέστε αυτόν τον ρόλο μόνο αφού δημιουργηθεί ο agent· δείτε τις
[προϋποθέσεις ταυτότητας του harness](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness#prerequisites).

### Τύποι εργαλείων που μπορεί να περιέχει ένα toolbox

Web Search · MCP · Azure AI Search · Code Interpreter · File Search · OpenAPI · **Agent-to-Agent
(A2A)** · Fabric IQ · Tool Search · Work IQ · Browser Automation · αναφορές Skill (σε προεπισκόπηση), καθώς και μια
**πολιτική (RAI) Guardrail** που εφαρμόζεται στο επίπεδο του toolbox.

> **Συμβουλή:** Χρησιμοποιήστε διακριτά ονόματα και σαφείς περιγραφές, ώστε το μοντέλο να ξεχωρίζει παρόμοια εργαλεία.
> Ελέγξτε τον [οδηγό toolbox](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/toolbox)
> για υποστήριξη ανά εργαλείο, περιοχή, μοντέλο και πρόγραμμα-πελάτη.

---

## 3. Δημιουργία toolbox

Με το `azure-ai-projects` πακέτο του μαθήματος, χρησιμοποιήστε το `project.toolboxes.create_version` και μια
ειδική για toolbox κλάση εργαλείων. Το παρακάτω παράδειγμα δημοσιεύει μια έκδοση που περιλαμβάνει την αναζήτηση τεκμηρίωσης του
Microsoft Learn μόνο για ανάγνωση. **Η εκτέλεσή του εγγράφει δεδομένα στο έργο σας στο Foundry.**. Αν έχετε ήδη
toolbox, παραλείψτε αυτό το βήμα και χρησιμοποιήστε το endpoint χρήσης του.

```python
import os

from azure.ai.projects import AIProjectClient
from azure.ai.projects.models import MCPToolboxTool
from azure.identity import AzureCliCredential
from dotenv import load_dotenv

load_dotenv()
with AzureCliCredential() as credential, AIProjectClient(
    endpoint=os.environ["FOUNDRY_PROJECT_ENDPOINT"], credential=credential
) as project:
    version = project.toolboxes.create_version(
        name="agent-tools",
        tools=[
            MCPToolboxTool(
                server_label="learn",
                server_url="https://learn.microsoft.com/api/mcp",
                allowed_tools=["microsoft_docs_search"],
                require_approval="always",
            )
        ],
    )
    print(version.name, version.version)
```

Ο δημόσιος διακομιστής MCP του Learn δεν χρειάζεται διαπιστευτήρια για την υπηρεσία προορισμού. Για έναν προστατευμένο διακομιστή,
διαμορφώστε μια **σύνδεση του Foundry** και αναφέρετέ την μέσω του `project_connection_id`· μην τοποθετείτε κλειδί API στον agent σας. Μπορείτε επίσης να διαχειρίζεστε toolbox μέσω του REST API,
του `azd`ή του Foundry Toolkit.

---

## 4. Χρήση toolbox από τον agent σας

Ένα toolbox εκθέτει ένα **endpoint MCP**. Υπάρχουν δύο μοτίβα:

| Ρόλος | Endpoint | Πότε να χρησιμοποιείται |
|------|----------|-------------|
| **Καταναλωτής toolbox** | `{project_endpoint}/toolboxes/{name}/mcp?api-version=v1` | Σύνδεση agents. Παρέχει πάντα την **προεπιλεγμένη έκδοση**. |
| **Προγραμματιστής toolbox** | `{project_endpoint}/toolboxes/{name}/versions/{version}/mcp?api-version=v1` | Δοκιμή μιας συγκεκριμένης έκδοσης πριν από την προώθησή της. |

> **Συνδέστε agents στο endpoint *καταναλωτή* Επειδή παρέχει πάντα την προεπιλεγμένη έκδοση,.** μπορείτε να προωθείτε νέες εκδόσεις
> χωρίς να αλλάξετε τον κώδικα του agent ή να τον αναπτύξετε ξανά **—**.

### Συνδέστε τον τοπικό agent

[`toolbox_agent.py`](../../../lesson-6-toolbox/toolbox_agent.py) χρησιμοποιεί `FoundryToolbox`, που παρέχεται από το πακέτο
προέκδοσης `agent-framework-foundry-hosting` . Σε αντίθεση με ένα hosted εργαλείο MCP που καλείται από την υπηρεσία μοντέλου,
αυτός ο προσαρμογέας εκτελείται στη διεργασία του agent σας. Ελέγχει την ταυτότητα για **τόσο** τον εντοπισμό εργαλείων όσο και τις κλήσεις εργαλείων
και αντιστοιχίζει τις ρυθμίσεις έγκρισης ανά εργαλείο του toolbox με αιτήματα έγκρισης του Agent Framework.

```python
from agent_framework.foundry import FoundryChatClient, FoundryToolbox

# In the sample, `credential` is your AzureCliCredential and `endpoint` is TOOLBOX_ENDPOINT.
toolbox = FoundryToolbox(credential, url=endpoint)
agent = FoundryChatClient(credential=credential).as_agent(name="ToolboxAgent", tools=[toolbox])
```

Ορίστε αυτές τις μεταβλητές στη ρίζα `.env`. Χρησιμοποιήστε το έμπιστο HTTPS endpoint του δικού σας toolbox:
ο προσαρμογέας στέλνει ένα διακριτικό bearer του Foundry σε αυτήν τη διεύθυνση URL.

```env
FOUNDRY_PROJECT_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>
TOOLBOX_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>/toolboxes/agent-tools/mcp?api-version=v1
FOUNDRY_MODEL=gpt-5.1
```

> **Πρώτα επαληθεύστε.** Χρησιμοποιήστε ένα πρόγραμμα-πελάτη MCP με έλεγχο ταυτότητας και το endpoint **συγκεκριμένης έκδοσης** και
> `tools/list` για να ελέγξετε τα ονόματα των εργαλείων. Η εμφάνιση καταλόγου επιβεβαιώνει τον εντοπισμό, όχι την πρόσβαση στην υπηρεσία προορισμού: δοκιμάστε μια
> κλήση εργαλείου μόνο για ανάγνωση προτού προωθήσετε την έκδοση.

### Εκτελέστε το δείγμα χρήσης

Από τον ριζικό κατάλογο του αποθετηρίου:

```bash
python lesson-6-toolbox/toolbox_agent.py
```

Ανοίξτε τη διεύθυνση URL του τοπικού DevUI που εμφανίζεται για τη θύρα **8096**. Αν σας ζητηθεί, χρησιμοποιήστε το διακριτικό DevUI που εμφανίζεται στο
τερματικό σας· προορίζεται μόνο για αυτήν την τοπική συνεδρία. Για το παραπάνω παράδειγμα, ζητήστε «Αναζήτησε στο Microsoft
Learn τις προϋποθέσεις για ένα toolbox του Foundry». Ελέγξτε το όνομα και τα ορίσματα του εργαλείου προτού
εγκρίνετε την αναζήτηση. Αν ο εντοπισμός ή η κλήση επιστρέψει `401` ή `403`, ελέγξτε ποια ταυτότητα αποκτά
πρόσβαση στο toolbox και, ξεχωριστά, ποια σύνδεση αποκτά πρόσβαση στην υπηρεσία προορισμού του.

Για να ελέγξετε τη σύνδεση του δείγματος **χωρίς Azure,**, εκτελέστε `python -m unittest discover -s tests -p test_toolbox_a2a.py`.
Χρησιμοποιεί διακομιστή MCP loopback και συνθετικό διακριτικό, όχι έργο του Foundry.

---

## 5. Διαχείριση εκδόσεων: ασφαλής διάθεση αλλαγών εργαλείων

Η διαχείριση εκδόσεων του Toolbox σάς δίνει ρητό έλεγχο ως προς το πότε τίθενται σε ισχύ οι αλλαγές:

1. **Δημιουργήστε** μια νέα έκδοση toolbox με το ενημερωμένο σύνολο εργαλείων.
2. **Δοκιμάστε** την στο endpoint συγκεκριμένης έκδοσης για (προγραμματιστές) .
3. **Προωθήστε** την στο `default_version` όταν είστε έτοιμοι.

Κάθε agent που δείχνει στο endpoint **καταναλωτή** λαμβάνει αυτόματα την προωθημένη έκδοση — **χωρίς
αλλαγές κώδικα και χωρίς επαναανάπτυξη**. (Η πρώτη έκδοση που δημιουργείτε προωθείται αυτόματα ως προεπιλεγμένη.)

Αυτό είναι το αντίστοιχο της διακυβέρνησης εργαλείων για μια ανάπτυξη blue/green: επικυρώνετε μια αλλαγή μεμονωμένα,
και έπειτα αλλάζετε την προεπιλογή για όλους τους καταναλωτές ταυτόχρονα.

---

## 6. Διακυβέρνηση: πώς το Toolbox βελτιώνει τον έλεγχο

Το Toolbox διαθέτει **διακυβέρνηση από προεπιλογή**. Οι μηχανισμοί διακυβέρνησης που πρέπει να γνωρίζετε:

- **RBAC.** Αναθέστε τον ρόλο **Foundry User** στο έργο του toolbox στον **προγραμματιστή** που
  διαχειρίζεται εκδόσεις και, για ροές OAuth, σε κάθε **τελικό χρήστη** του οποίου η ταυτότητα διαμεσολαβείται.
  Οι prompt agents χρειάζονται επίσης την ανάθεση στην ταυτότητα της δικής τους παρουσίας. Για hosted agents,
  επαληθεύστε την ταυτότητα καλούντος και τις απαιτήσεις ελέγχου ταυτότητας της σύνδεσης, αντί να υποθέσετε ότι
  τα δικαιώματα του προγραμματιστή σας μεταφέρονται στο περιβάλλον εκτέλεσης.
- **Κεντρικά διαχειριζόμενα διαπιστευτήρια.** Τα διαπιστευτήρια εργαλείων αποθηκεύονται στις **συνδέσεις**, του Foundry, όχι στον κώδικα του agent
  ή σε `.env` αρχεία. Η πλατφόρμα τα εισάγει και ανανεώνει τα διακριτικά κατά τον χρόνο εκτέλεσης.
- **Guardrails (πολιτική RAI).** Επισυνάψτε μια ονομαστική πολιτική υπεύθυνης ΤΝ σε μια έκδοση toolbox μέσω του
  `policies.rai_config.rai_policy_name`. Εκτελείται στο **επίπεδο του toolbox**, ανεξάρτητα από οποιοδήποτε
  φίλτρο περιεχομένου επιπέδου μοντέλου, ελέγχοντας τις εισόδους και τις εξόδους των εργαλείων.
- **Η έγκριση MCP.** `tools/list` αναφέρει την πολιτική ανά εργαλείο. Το endpoint του toolbox **δεν**
  αποκλείει `tools/call` για το `require_approval="always"`: το **περιβάλλον εκτέλεσης του agent** πρέπει να σταματά και να περιμένει
  την απόφαση του χρήστη πριν από κάθε κλήση. Μην παρακάμπτετε την πολιτική μεταδεδομένων του προσαρμογέα με μια
  γενική ρύθμιση «να μη ζητείται ποτέ». Δείτε την ενότητα [Επιβολή έγκρισης εργαλείων](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/use-toolbox-hosted-agent#enforce-tool-approval).
- **Ιδιωτική δικτύωση.** Το Toolbox υποστηρίζει διαμορφώσεις εικονικού δικτύου για επιχειρήσεις που
  διατηρούν την κίνηση εντός του δικτύου τους.
- **Ορατότητα.** Επειδή τα εργαλεία καταλογογραφούνται κεντρικά, αποκτάτε επιτέλους απογραφή όσων
  υπάρχουν και των χρηστών τους.

---

## Πρακτικές ασκήσεις

1. **Αναδιαμορφώστε το Μάθημα 4.** Ο agent του Μαθήματος 4 ορίζει σταθερά το εργαλείο MCP του Microsoft Learn στον κώδικα. Σχεδιάστε πώς θα
   μεταφέρατε αυτό το εργαλείο σε ένα `agent-tools` toolbox και θα κατευθύνατε ξανά το `main.py` στο endpoint καταναλωτή του toolbox. Τι αλλάζει στο
   ; Τι δεν θα βρίσκεται πλέον εκεί; `main.py`;
2. **Σχεδιάστε μια αναβάθμιση έκδοσης.** Πρέπει να προσθέσετε ένα εργαλείο Web Search σε ένα ενεργό toolbox που χρησιμοποιείται από πέντε
   agents. Περιγράψτε τη σειρά δημιουργία → δοκιμή → προώθηση και εξηγήστε γιατί κανένας από τους πέντε agents
   δεν χρειάζεται να αναπτυχθεί ξανά.
3. **Επιλέξτε τις ταυτότητες ελέγχου ταυτότητας.** Για έναν hosted agent που καλεί ένα εργαλείο MCP βασισμένο σε OAuth μέσω ενός
   toolbox, αναφέρετε ποιες ταυτότητες χρειάζονται τον ρόλο **Foundry User** και γιατί.
4. **Τοποθέτηση guardrail.** Εξηγήστε τη διαφορά ανάμεσα σε ένα φίλτρο περιεχομένου επιπέδου μοντέλου και ένα
   guardrail toolbox και δώστε ένα σενάριο όπου χρειάζεστε συγκεκριμένα το guardrail του toolbox.

---

## Σχετικά: skills

Ένα toolbox κοινοποιεί **εργαλεία** (— πράγματα που μπορεί να καλέσει ένας agent). Ένα **skill** κοινοποιεί **οδηγίες** (— ένα πακεταρισμένο σύνολο τεχνογνωσίας με εκδόσεις που ακολουθεί ένας agent). [Μάθημα 14](../lesson-14-memory-and-skills/README.md) (σε προεπισκόπηση) συγκρίνει τα δύο και δείχνει πώς δημιουργείται και διαχειρίζεται η έκδοση ενός skill.

---

## Πόροι

- [Δημιουργία, δοκιμή και ανάπτυξη toolbox στο Foundry](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/toolbox)
- [Κατάλογος εργαλείων — Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/tool-catalog)
- [Microsoft Agent Framework — πάροχος Microsoft Foundry (εργαλεία)](https://learn.microsoft.com/agent-framework/agents/providers/microsoft-foundry)
- [Επισκόπηση guardrails](https://learn.microsoft.com/azure/foundry/guardrails/guardrails-overview)
- [Ξεκινήστε με το Foundry στο VS Code (Foundry Toolkit)](https://learn.microsoft.com/azure/ai-foundry/how-to/develop/get-started-projects-vs-code)
- [Model Context Protocol](https://modelcontextprotocol.io/)
- [Επισκόπηση Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Prompt agents στο Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Χρήση του harness Microsoft Copilot με prompt agents (σε προεπισκόπηση)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Ανακοίνωση του harness Microsoft Copilot και ανθεκτικότητα hosted agents](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agents που υποστηρίζονται από το harness Microsoft Copilot στο Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Σύγκριση δηλωτικών και προσαρμοσμένων πρακτόρων μηχανής για το Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Ενοποίηση του Microsoft Agent Framework με το Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)

---

**Προηγούμενο:** [Μάθημα 5 — Φιλοξενούμενοι πράκτορες παραγωγής](../lesson-5-hosted-agents-production/README.md)
&nbsp;·&nbsp; **Επόμενο:** [Μάθημα 7 — Πολλαπλοί πράκτορες & A2A](../lesson-7-multi-agent-a2a/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Αποποίηση ευθυνών**:
Αυτό το έγγραφο έχει μεταφραστεί χρησιμοποιώντας την υπηρεσία μετάφρασης με τεχνητή νοημοσύνη [Co-op Translator](https://github.com/Azure/co-op-translator). Ενώ επιδιώκουμε την ακρίβεια, παρακαλούμε να έχετε υπόψη ότι οι αυτοματοποιημένες μεταφράσεις ενδέχεται να περιέχουν λάθη ή ανακρίβειες. Το πρωτότυπο έγγραφο στη μητρική του γλώσσα πρέπει να θεωρείται η αυθεντική πηγή. Για κρίσιμες πληροφορίες, συνιστάται επαγγελματική ανθρώπινη μετάφραση. Δεν φέρουμε ευθύνη για τυχόν παρεξηγήσεις ή λανθασμένες ερμηνείες που προκύπτουν από τη χρήση αυτής της μετάφρασης.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->