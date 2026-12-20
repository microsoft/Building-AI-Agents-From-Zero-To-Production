# Μάθημα 4: Ανάπτυξη agent με Microsoft Foundry Hosted Agents + ChatKit

Σε αυτό το μάθημα θα δείτε πώς να αναπτύξετε στο Microsoft Foundry έναν agent που χρησιμοποιεί εργαλεία ως hosted agent και να δημιουργήσετε ένα frontend βασισμένο στο ChatKit για την αλληλεπίδραση μαζί του.

## Αρχιτεκτονική

Ο hosted agent είναι ένας **μεμονωμένος `DevOnboardingAgent`** (που εκτελείται στο `gpt-5.1`) και απαντά σε ερωτήσεις ένταξης προγραμματιστών χρησιμοποιώντας δύο φιλοξενούμενα εργαλεία: ένα εργαλείο **File Search** στο vector store του καταλόγου εργαζομένων και το εργαλείο **Microsoft Learn MCP** . Ένα frontend React με ChatKit επικοινωνεί με ένα backend FastAPI, το οποίο καλεί τον agent μέσω του **Responses API**.

```mermaid
flowchart TD
    U["User's Browser<br/>ChatKit React frontend<br/>localhost:3000"] -->|HTTP / SSE| B["ChatKit Backend<br/>FastAPI + SQLite store<br/>localhost:8001"]
    B -->|Foundry Responses API| A

    subgraph F["Microsoft Foundry (Hosted Agent)"]
        A["DevOnboardingAgent<br/>model: gpt-5.1"]
        A --> T1["File Search tool<br/>employee-directory vector store"]
        A --> T2["Microsoft Learn MCP tool<br/>learn.microsoft.com/api/mcp"]
    end
```

## Προαπαιτούμενα

1. **Έργο Microsoft Foundry** σε περιοχή που υποστηρίζει hosted agents και τα εργαλεία που χρησιμοποιείτε
   (Το παράδειγμα του μαθήματος χρησιμοποιεί το North Central US· ελέγξτε την [τρέχουσα διαθεσιμότητα](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents))
2. **Azure CLI** με έλεγχο ταυτότητας (`az login`)
3. **Azure Developer CLI** (`azd`) με την επέκταση Microsoft Foundry για την προτεινόμενη ανάπτυξη
4. **Python 3.13** για το περιβάλλον εκτέλεσης του hosted agent (Το ChatKit υποστηρίζει επίσης Python 3.12)και **Node.js 22.12+** για το Vite
5. Μια `gpt-5.1` ανάπτυξη και ένα vector store καταλόγου εργαζομένων **στο ίδιο έργο**. Χρησιμοποιήστε το [σκριπτ ρύθμισης του vector store του μαθήματος](../../../setup_vector_store.py) αν χρειάζεται.
6. Ο **ρόλος Foundry Project Manager** για την ανάπτυξη, καθώς και την κατάλληλη πρόσβαση σε μοντέλα και εργαλεία για την ταυτότητα του agent. Δείτε τις [άδειες hosted agent](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-permissions).

## Γρήγορη εκκίνηση

> **Γιατί hosted agent?** Ένας prompt agent επιτρέπει στο Foundry να εκτελεί μια διαμόρφωση μοντέλου, οδηγιών
> και υποστηριζόμενων εργαλείων· ένας hosted agent εκτελεί τον δικό σας κώδικα και framework.
> Σε αυτό το μάθημα διατηρείτε τον έλεγχο του orchestration του Microsoft Agent Framework, των εξαρτήσεων και των μελλοντικών
> μεταβιβάσεων, ενώ το Foundry διαχειρίζεται τη φιλοξενία.
> Η παρακάτω ανάπτυξη ξεκινά με έναν agent ένταξης που χρησιμοποιεί ένα εργαλείο, όχι με την πλήρη ροή εργασιών πολλαπλών agent
> των Μαθημάτων 2–3.
> Δείτε ξανά την ενότητα [Επιλογή τύπου agent στο Μάθημα 1](../lesson-1-agent-design/README.md#choosing-an-agent-type)
> προτού επιλέξετε περιβάλλον εκτέλεσης για το δικό σας σενάριο.

### 1. Ρύθμιση μεταβλητών περιβάλλοντος

```bash
cd lesson-4-agentdeployment
cp .env.example .env
# Set AZURE_AI_PROJECT_ENDPOINT, VECTOR_STORE_ID and the actual MODEL_DEPLOYMENT name.
```

### 2. Ανάπτυξη του Hosted Agent

**Επιλογή A: Ανάπτυξη πηγαίου κώδικα με `azd` (συνιστάται· δεν απαιτείται Docker ή registry).** Ξεκινήστε από το
`lesson-4-agentdeployment`. Το manifest χρησιμοποιεί το υπάρχον έργο και μοντέλο· μην προμηθευτείτε
νέο έργο μόνο και μόνο για να εκτελέσετε αυτό το δείγμα. Με `azd` 1.40.2 και την `azure.ai.agents` 1.3.1
επέκταση, ένα μη διαδραστικό scaffold Python χρησιμοποιεί από προεπιλογή ανάπτυξη κώδικα. Εδώ το πρότυπο
την επιλέγει ήδη: `codeConfiguration` καθορίζει Python 3.13 και `main.py`. `azd deploy` ανεβάζει
τον πηγαίο κώδικα για απομακρυσμένη δημιουργία· δεν **δημιουργεί** το παρακείμενο Dockerfile. Το αρχείο
[`.agentignore`](../../../lesson-4-agentdeployment/hosted-agent/.agentignore) εξαιρεί το εικονικό περιβάλλον, τα `.env` αρχεία και
άλλα τοπικά τεχνουργήματα από τη μεταφόρτωση. Οι αναπτύξεις και οι κλήσεις ενδέχεται να επιφέρουν χρεώσεις.

```bash
azd ext install microsoft.foundry
azd auth login
azd ai agent init --template ./hosted-agent/azure.yaml --src ./onboarding-deploy \
  --agent-name "<your-unique-agent-name>" --project-id "<existing-foundry-project-ARM-ID>" \
  --model-deployment "<existing-gpt-5.1-deployment-name>" --no-prompt
cd onboarding-deploy
azd env set MODEL_DEPLOYMENT "<existing-gpt-5.1-deployment-name>"
azd env set VECTOR_STORE_ID "<employee-directory-vector-store-id>"
azd deploy --no-prompt
azd ai agent show --output json
azd ai agent doctor
```

Χρησιμοποιήστε έναν νέο κατάλογο προορισμού για το `init`· εκτελέστε τις επόμενες `azd` εντολές και κάντε αλλαγές στον agent σε αυτό το
αρχικοποιημένο αντίγραφο. Χρησιμοποιήστε το **αναγνωριστικό πόρου** του έργου για το `--project-id`, όχι το τελικό σημείο HTTPS API του.
Η ανάπτυξη διαβάζει το `azd` περιβάλλον, **όχι** το μάθημά σας `.env`. Το Foundry εισάγει `FOUNDRY_PROJECT_ENDPOINT`;
τις τιμές μοντέλου και vector store που παρέχονται στο manifest. Περιμένετε μέχρι η έκδοσή σας να εμφανίσει την κατάσταση
**ενεργή**, και, στη συνέχεια, ορίστε το `HOSTED_AGENT_NAME` στο μάθημα `.env` στο **όνομα του αναπτυγμένου agent**
από το `show`. Αν χρησιμοποιήσετε το όνομα agent κάποιου άλλου, θα δημιουργήσετε μια έκδοση του δικού του agent.
Για να ελέγξετε το τελικό σημείο, τα αρχεία συνεδρίας και τα αρχεία καταγραφής, δείτε την ενότητα [Λειτουργία αναπτυγμένου hosted
agent](../lesson-5-hosted-agents-production/README.md#operate-a-deployed-hosted-agent).
Δείτε την ενότητα [Φιλοξενία με το Agent Framework](https://learn.microsoft.com/azure/foundry/how-to/develop/framework-hosted-agents).

**Επιλογή B: Καταχώριση δικού σας κοντέινερ Linux.** Χρησιμοποιήστε ένα υπάρχον registry. Χρειάζεστε δικαίωμα push
και η διαχειριζόμενη ταυτότητα του έργου Foundry χρειάζεται τον ρόλο **AcrPull** (ή τον ρόλο **Container Registry Repository
Reader** σε registry με ενεργοποιημένο ABAC). Δείτε τις [απαιτήσεις και τα δικαιώματα κοντέινερ](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent).
Ορίστε το `IMAGE_URI` στο μάθημα `.env` στον διακομιστή σύνδεσης του registry, στο αποθετήριο και σε μια μοναδική ετικέτα.
Από το `lesson-4-agentdeployment`:

```bash
cd hosted-agent
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
az acr login --name <your-acr>
python deploy.py --build  # build linux/amd64, push and register; use --deploy if already pushed
python deploy.py --status <returned-version>
```

το Foundry προμηθεύει αυτόματα κάθε καταχωρισμένη έκδοση. Το προαιρετικό [Bicep του registry](../../../lesson-4-agentdeployment/hosted-agent/infra/main.bicep)
δημιουργεί μόνο ένα ACR και μια ομάδα πόρων· δεν ρυθμίζει το Foundry ούτε εκχωρεί ρόλους registry.

### 3. Εκκίνηση του Backend ChatKit

Σε ένα **νέο τερματικό στη ρίζα του αποθετηρίου**:

```bash
cd lesson-4-agentdeployment/chatkit-server
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

Ο διακομιστής φορτώνει το `../.env`. Επισκεφθείτε το `http://127.0.0.1:8001/health` για να ελέγξετε την τοπική ετοιμότητα
χωρίς να καλέσετε το Foundry. Όταν στέλνετε μήνυμα, χρησιμοποιεί την ταυτότητα προγραμματιστή σας και την προεπιλεγμένη έκδοση του agent που ορίστηκε
. Το ChatKit διατηρεί το δικό του τοπικό αντίγραφο συνομιλίας SQLite και στέλνει τα πρόσφατα μηνύματα
σε κάθε σειρά συνομιλίας.

### 4. Εκκίνηση του Frontend ChatKit

Σε ένα ακόμη **νέο τερματικό στη ρίζα του αποθετηρίου**:

```bash
cd lesson-4-agentdeployment/chatkit-server/frontend
npm ci
npm run dev
```

Ανοίξτε το `http://localhost:3000`. Το Vite προωθεί `/chatkit` προς το `127.0.0.1:8001`· αν αλλάξετε τη θύρα του
backend, ορίστε το `BACKEND_URL` κατά την εκκίνηση του Vite. Και οι δύο διακομιστές είναι **τοπικά δείγματα για έναν χρήστη**.
Το backend δέχεται `/chatkit` αιτήματα μόνο από την ακριβή προέλευση του προγράμματος περιήγησης
`http://localhost:3000` με τύπο περιεχομένου `application/json` . Τα αιτήματα με Origin που λείπει,
`null`ή είναι διαφορετικό απορρίπτονται, συμπεριλαμβανομένων των κλήσεων API από τη γραμμή εντολών χωρίς Origin.
Αυτοί οι έλεγχοι αιτημάτων του προγράμματος περιήγησης δεν αποτελούν έλεγχο ταυτότητας.
Μην εκθέτετε το proxy ή το backend σε άλλους χρήστες. Η παραγωγική χρήση απαιτεί έλεγχο ταυτότητας, πλαίσιο store ανά χρήστη,
διαδρομή ίδιας προέλευσης και καταχωρισμένο δημόσιο `/chatkit` κατά τη δημιουργία του frontend. Το πρόγραμμα περιήγησης χρειάζεται επίσης πρόσβαση στο CDN του OpenAI ChatKit. `VITE_CHATKIT_API_DOMAIN_KEY`
κατά τη δημιουργία του frontend.

### 5. Δοκιμή της εφαρμογής

Ανοίξτε το `http://localhost:3000` στο πρόγραμμα περιήγησής σας και δοκιμάστε τα εξής ερωτήματα:

**Αναζήτηση εργαζομένων:**
- «Μόλις ξεκίνησα εδώ! Έχει εργαστεί κανείς στη Microsoft;»
- «Ποιος έχει εμπειρία με το Azure Functions;»

**Εκπαιδευτικοί πόροι:**
- «Δημιούργησε μια μαθησιακή διαδρομή για το Kubernetes»
- «Ποιες πιστοποιήσεις θα πρέπει να αποκτήσω για αρχιτεκτονική cloud;»

**Βοήθεια προγραμματισμού:**
- «Βοήθησέ με να γράψω κώδικα Python για σύνδεση στο CosmosDB»
- «Δείξε μου πώς να δημιουργήσω ένα Azure Function»

**Ερωτήσεις που καλύπτουν δύο εργαλεία:**
- «Ξεκινώ ως μηχανικός cloud. Με ποιον θα πρέπει να συνδεθώ και τι θα πρέπει να μάθω;»

## Δομή έργου

```
lesson-4-agentdeployment/
├── .env.example                 # Environment variables template
├── README.md                    # This file
├── hosted-agent/               # Microsoft Foundry hosted agent
│   ├── main.py                 # Single tool-using onboarding agent
│   ├── requirements.txt        # Python dependencies
│   ├── Dockerfile              # Container definition
│   ├── deploy.py               # Optional SDK container registration
│   └── azure.yaml              # azd source deployment and runtime environment
└── chatkit-server/             # ChatKit server application
    ├── app.py                  # FastAPI backend
    ├── store.py                # SQLite persistence layer
    ├── requirements.txt        # Python dependencies
    └── frontend/               # React frontend
        ├── package.json
        ├── vite.config.ts
        ├── tsconfig.json
        ├── index.html
        └── src/
            ├── main.tsx
            ├── App.tsx
            ├── App.css
            └── index.css
```

## Ο Agent και τα εργαλεία του

Ο hosted agent είναι ένας **μεμονωμένος agent** (`DevOnboardingAgent`, ο οποίος ορίζεται στο `hosted-agent/main.py`) και καλύπτει τρεις τομείς ένταξης. Αντί να ενορχηστρώνει ξεχωριστούς υπο-agent, παρέχει κάθε δυνατότητα ως εργαλείο (ή βασίζεται απευθείας στο μοντέλο):

| Δυνατότητα | Τρόπος υλοποίησης | Εργαλείο |
|-----------|------------------|------|
| **Αναζήτηση εργαζομένων και διασυνδέσεις** | File Search φιλοξενούμενο στο Foundry, πάνω στο vector store του καταλόγου εργαζομένων | `client.get_file_search_tool(vector_store_ids=[...])` |
| **Μάθηση και εκπαίδευση** | Διακομιστής Microsoft Learn MCP (φιλοξενούμενο εργαλείο MCP) | `client.get_mcp_tool(url="https://learn.microsoft.com/api/mcp")` |
| **Βοήθεια προγραμματισμού** | Υλοποιείται απευθείας από το `gpt-5.1` μοντέλο — χωρίς εξωτερικό εργαλείο | — |

Ο agent δημιουργείται με το `Agent(client=client, ...)` και εξυπηρετείται στη θύρα 8088 με το
`ResponsesHostServer(agent).run()`. Ο προσαρμογέας του host διαχειρίζεται το ιστορικό Responses· το εσωτερικό πρόγραμμα-πελάτης του μοντέλου
δεν αποθηκεύει και δεύτερο αντίγραφο του ιστορικού συνομιλίας.

> **Σημείωση σχεδιασμού.** Σε παλαιότερες εκδόσεις αυτού του μαθήματος χρησιμοποιούνταν μια `HandoffBuilder` ροή εργασιών πολλαπλών agent (Triage → εξειδικευμένοι agent). Ο agent που παρέχεται είναι ένας agent με εργαλεία, κάτι που απλοποιεί την ανάπτυξη και τη συλλογιστική για ερωταπαντήσεις τύπου ένταξης. Για παράδειγμα ενορχήστρωσης πολλαπλών agent και μεταβιβάσεων, δείτε τα Μαθήματα 2 και 3.

## Δοκιμή λειτουργίας του Hosted Agent (Πύλη CI)

Η «επιτυχής» ανάπτυξη ενός hosted agent αποδεικνύει μόνο ότι το επίπεδο ελέγχου αποδέχτηκε τον
ορισμό — δεν **αποδεικνύει** ότι ο agent απαντά πραγματικά. Μια εξάρτηση που λείπει,
λανθασμένη δρομολόγηση μοντέλου ή ληγμένη σύνδεση μπορεί να αφήσει έναν agent που εμφανίζεται ενεργός αλλά δεν απαντά.

Αυτό το μάθημα περιλαμβάνει μια ελαφριά **δοκιμή λειτουργίας** που λειτουργεί ως γρήγορη και οικονομική πύλη μετά την ανάπτυξη. Χρησιμοποιεί την
ενέργεια GitHub [AI Smoke Test](https://github.com/marketplace/actions/ai-smoke-test)
για να στείλει μέσω POST προτροπές στο Foundry **Responses** τελικό σημείο
(`POST {project_endpoint}/agents/{agent_name}/endpoint/protocols/openai/responses`)
και να επαληθεύσει το κείμενο που επιστρέφεται. Εντοπίζει σε δευτερόλεπτα προβληματικές αναπτύξεις, παλινδρομήσεις ελέγχου ταυτότητας,
αλλαγές στην προτροπή συστήματος και προβλήματα στη διαχείριση νημάτων συνομιλίας.

> Οι δοκιμές λειτουργίας **δεν** αντικαθιστούν τις πλήρεις αξιολογήσεις του
> [Μαθήματος 3](../lesson-3-agent-evals/README.md) — τις συμπληρώνουν. Οι δοκιμές λειτουργίας απαντούν στο ερώτημα
> αν *"είναι προσβάσιμος ο agent, αν αποκρίνεται και αν ακολουθεί βασικές προσδοκίες για τις προτροπές?"*;
> ενώ οι αξιολογήσεις απαντούν στο ερώτημα *"πόσο καλή είναι η απάντηση?"*. . Εκτελείτε την οικονομική πύλη σε κάθε ανάπτυξη.

### Τι ελέγχεται

Ο κατάλογος βρίσκεται στο [`hosted-agent/tests/smoke-tests.json`](../../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json)
και δοκιμάζει τους τρεις τομείς του agent, καθώς και την τήρηση των προτροπών και τη διαχείριση συνομιλιών πολλών σειρών:

| Δοκιμή | Τι επαληθεύει |
|------|------------------|
| `reachability` | Ο agent αποκρίνεται με μη κενό κείμενο σχετικό με το θέμα |
| `employee-search` | Ο τομέας αναζήτησης αρχείων επιστρέφει έγκυρη `200` (απάντηση που βασίζεται σε δεδομένα) |
| `learning-path` | Ο τομέας μάθησης επαναλαμβάνει το θέμα και δίνει απάντηση τύπου μαθησιακής διαδρομής |
| `coding-assistance` | Ο τομέας προγραμματισμού επιστρέφει απάντηση Python με μορφή κώδικα |
| `prompt-adherence-offtopic` | Η απάντηση αποφεύγει συγκεκριμένους όρους συνταγών για κέικ· αυτό είναι ένας δείκτης, όχι αξιολόγηση ποιότητας |
| `threading-turn-1/2` | Η κατάσταση της συνομιλίας διατηρείται μεταξύ σειρών μέσω του `previous_response_id` |

### Εκτέλεση στο CI

Η [ροή εργασιών επικύρωσης του μαθήματος Foundry](../../../.github/workflows/smoke-test-hosted-agent.yml)
ελέγχει τη συμπεριφορά Python, τη δημιουργία του frontend, τη συσκευασία ανάπτυξης και την τεκμηρίωση χωρίς λογαριασμό
Azure. Δείτε την ενότητα [Επικύρωση των δειγμάτων](../README.md#validate-the-samples) για τις τοπικές εντολές.
Η δοκιμή λειτουργίας με σύνδεση στο Azure είναι ξεχωριστή: στις Actions, επιλέξτε **Foundry course validation → Εκτέλεση
ροής εργασιών** στο `main`, επιλέξτε `hosted` και δώστε της έναν υπάρχοντα agent. Στέλνει προτροπές με χρέωση·
δεν αναπτύσσει πόρους.

Ρυθμίστε αυτές τις **μεταβλητές** και **τα μυστικά** του αποθετηρίου για τη δοκιμή λειτουργίας:

| Τύπος | Όνομα | Τιμή |
|------|------|-------|
| Μεταβλητή | `FOUNDRY_PROJECT_ENDPOINT` | `https://<account>.services.ai.azure.com/api/projects/<project>` |
| Μεταβλητή | `HOSTED_AGENT_NAME` | Όνομα αναπτυγμένου agent (π.χ. `dev-onboarding` — πρέπει να αντιστοιχεί στην ανάπτυξή σας) |
| Μυστικό | `AZURE_CLIENT_ID` / `AZURE_TENANT_ID` / `AZURE_SUBSCRIPTION_ID` | Ομοσπονδιακή ταυτότητα OIDC για `azure/login` |

Η ταυτότητα του runner χρειάζεται τον ρόλο **Foundry User** στο **εύρος του έργου Foundry** για τις λειτουργίες Responses και συνομιλιών αυτού του
δείγματος. Παλαιότερα, αυτός ο ρόλος ονομαζόταν **Azure AI User**;
το αναγνωριστικό του ρόλου παραμένει ίδιο. Χρησιμοποιήστε το αναγνωριστικό ρόλου κατά τη σταδιακή μετονομασία:

```bash
az role assignment create \
  --assignee <object-id-or-appId-of-runner-identity> \
  --role "53ca6127-db72-4b80-b1b0-d745d6d5456d" \
  --scope "/subscriptions/<sub>/resourceGroups/<rg>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>"
```

### Τοπική εκτέλεση

Μπορείτε να εκτελέσετε τον ίδιο κατάλογο πριν από την προώθηση των αλλαγών. Αποκτήστε ένα διακριτικό πρόσβασης στο επίπεδο δεδομένων με εύρος
`https://ai.azure.com/` και ορίστε την ανάπτυξή σας για τον runner:

```bash
# From the course repo root; the runner can obtain a token from your active az login.
git clone --branch v1.0.1 --depth 1 https://github.com/JFolberth/ai-smoketest
python ai-smoketest/scripts/smoke-tests.py \
  --project-endpoint "https://<account>.services.ai.azure.com/api/projects/<project>" \
  --agent-name dev-onboarding \
  --tests-file lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json
```

Κωδικοί εξόδου: `0` όλα επιτυχή, `1` ένας ισχυρισμός απέτυχε, `2` σφάλμα runner (μη έγκυρος κατάλογος / διακριτικό).

## Τι έχει επικυρωθεί

Έλεγχος στις 10 Δεκεμβρίου 2026 σε ένα προσωρινό έργο Microsoft Foundry με ανάπτυξη `gpt-5.1` .

| Βήμα | Αποτέλεσμα |
|------|--------|
| `setup_vector_store.py` περιμένει την ευρετηρίαση και έπειτα ο agent απαντά σε ερωτήσεις για τον κατάλογο εργαζομένων | Εκτελέστηκε ζωντανά |
| Εκτέλεση hosted agent τοπικά: τεκμηριωμένη απάντηση από τον κατάλογο και απάντηση προγραμματισμού | Εκτελέστηκε ζωντανά |
| Ανάπτυξη πηγαίου κώδικα με την επιλογή A, `show`, `doctor`, δύο κλήσεις σε μία συνεδρία που ανακαλούν την πρώτη σειρά | Εκτελέστηκε ζωντανά με παλαιότερη έκδοση της `azure.ai.agents` επέκτασης (beta.22) και ξανά με την `azd` 1.40.2 και `azure.ai.agents` 1.3.1 |
| Περιπτώσεις δοκιμών Smoke στο `hosted-agent/tests/smoke-tests.json` έναντι του αναπτυγμένου agent | Η πρώτη εκτέλεση πέρασε 6 από τις 7 δοκιμές, επειδή ο agent απάντησε σε ένα αίτημα εκτός θέματος. Οι οδηγίες εύρους στο `main.py` αυστηροποιήθηκαν και η επανάληψη πέρασε έπειτα 7 από τις 7 δοκιμές και στις δύο αλυσίδες εργαλείων |
| Το backend του ChatKit απέναντι στον αναπτυγμένο agent: απάντηση σε ροή, αναπαραγωγή συνομιλίας μετά από επανεκκίνηση | Εκτελέστηκε ζωντανά μόνο με την προηγούμενη έκδοση της επέκτασης. Το frontend δημιουργήθηκε, αλλά δεν δοκιμάστηκε μέσω browser |
| `azd ai agent delete --force` | Εκτελέστηκε ζωντανά· ο agent και οι εκδόσεις του καταργήθηκαν |
| Δοκιμές εκτός σύνδεσης (`hosted-agent` 2, `chatkit-server` 4), δημιουργία container και `/readiness` probe | Οι δοκιμές και η δημιουργία του container ολοκληρώνονται με επιτυχία τοπικά· `/readiness` επιστρέφει HTTP 200 και ο έλεγχος εύρυθμης λειτουργίας του Docker περνά. Αυτά έχουν ρυθμιστεί ως έλεγχοι CI για pull request· η αναθεωρημένη ροή εργασιών δεν έχει εκτελεστεί ακόμη στο GitHub |

**Δεν εκτελέστηκε:** Επιλογή Β (`deploy.py` ώθηση στο δικό σας μητρώο και καταχώριση της εικόνας), η
χειροκίνητη εργασία smoke test του GitHub Actions και η δημιουργία container CI που φιλοξενείται στο GitHub.

## Αντιμετώπιση προβλημάτων

### Ο agent δεν αποκρίνεται
- Επαληθεύστε ότι ο φιλοξενούμενος agent έχει αναπτυχθεί και εκτελείται στο Microsoft Foundry
- Ελέγξτε ότι `HOSTED_AGENT_NAME` αντιστοιχεί στην ανάπτυξή σας και ότι μια έκδοση release είναι **ενεργή**

### Σφάλματα vector store
- Βεβαιωθείτε ότι `VECTOR_STORE_ID` έχει οριστεί σωστά
- Επαληθεύστε ότι το vector store περιέχει τα δεδομένα των εργαζομένων

### Σφάλματα ελέγχου ταυτότητας
- Εκτελέστε `az login` για ανανέωση των διαπιστευτηρίων
- Βεβαιωθείτε ότι έχετε πρόσβαση στο έργο του Microsoft Foundry

## Πόροι

- [Φιλοξενούμενοι agent του Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [Παραδείγματα αυτοφιλοξενούμενου OpenAI ChatKit](https://github.com/openai/openai-chatkit-advanced-samples)
- [Azure Developer CLI](https://learn.microsoft.com/en-us/azure/developer/azure-developer-cli/overview)
- [Ενέργεια AI Smoke Test του GitHub](https://github.com/marketplace/actions/ai-smoke-test)
- [Smoke test των agent του Microsoft Foundry με το GitHub Actions (ιστολόγιο)](https://techcommunity.microsoft.com/blog/azuredevcommunityblog/smoke-test-microsoft-foundry-agents-with-github-actions/4531912)
- [Επισκόπηση του Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Agent προτροπών στο Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Χρήση του Microsoft Copilot harness με agent προτροπών (προεπισκόπηση)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Ανακοίνωση του Microsoft Copilot harness και ανθεκτικότητα φιλοξενούμενων agent](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agent που βασίζονται στο Microsoft Copilot harness στο Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Σύγκριση δηλωτικών agent και agent προσαρμοσμένης μηχανής για το Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Ενσωμάτωση του Microsoft Agent Framework με το Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Έλεγχος πρόσβασης βάσει ρόλων στο Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

## Επόμενα βήματα

Για έναν **ειδικό δοκιμαστικό agent**, εκτελέστε `azd ai agent show --output json` στο αρχικοποιημένο αντίγραφο
και επιβεβαιώστε το όνομα πριν από την εκτέλεση `azd ai agent delete --force`. Αυτό διαγράφει **όλες τις εκδόσεις**
και τερματίζει τις συνεδρίες του agent. Καταργήστε τυχόν δοκιμαστικές συνομιλίες, το employee-directory
vector store **και το ξεχωριστά μεταφορτωμένο αρχείο προέλευσής του** μόνο αν τα δημιουργήσατε για αυτήν την άσκηση.
Καταργήστε τυχόν εικόνες που δημιουργήσατε. Διαγράψτε μια ειδική εργαστηριακή
ομάδα πόρων μόνο αφού επιβεβαιώσετε ότι δεν περιέχει κοινόχρηστα έργα, μοντέλα ή δεδομένα. Διακόψτε τους
τοπικούς διακομιστές και διαγράψτε `chatkit-server/chatkit_onboarding.db` αν δεν χρειάζεστε πλέον το αντίγραφό του.

Ο agent σας εκτελείται σε υποδομή που διαχειρίζεται η Microsoft. Για να τον μεταφέρετε σε παραγωγή επιχειρησιακής κλίμακας —
ελέγχοντας πού αποθηκεύονται τα δεδομένα του ((κυριαρχία δεδομένων, ιδιωτική δικτύωση, χρήση δικού σας Azure
Cosmos DB / Storage / AI Search) και διακυβέρνηση των εργαλείων του — συνεχίστε στο
**[Μάθημα 5: Φιλοξενούμενοι agent σε παραγωγή](../lesson-5-hosted-agents-production/README.md)**, το οποίο
εξηγεί την κρίσιμη διαφορά μεταξύ **Hosted Agents** και **Capability Hosts**.

Αφού αναπτυχθεί ο agent, μπορείτε επίσης να [τον εκτελείτε βάσει χρονοδιαγράμματος με ρουτίνες](../lesson-10-routines/README.md)
((προεπισκόπηση)) και [να τον παρακολουθείτε σε παραγωγή](../lesson-12-production-monitoring/README.md).
Για να ελέγχετε τις αλλαγές με smoke test και αξιολογήσεις και, στη συνέχεια, να προωθείτε μια δοκιμασμένη έκδοση, δείτε
[Μάθημα 13: CI/CD για Agents](../lesson-13-agent-cicd/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Αποποίηση ευθυνών**:
Αυτό το έγγραφο έχει μεταφραστεί χρησιμοποιώντας την υπηρεσία μετάφρασης με τεχνητή νοημοσύνη [Co-op Translator](https://github.com/Azure/co-op-translator). Ενώ επιδιώκουμε την ακρίβεια, παρακαλούμε να έχετε υπόψη ότι οι αυτοματοποιημένες μεταφράσεις ενδέχεται να περιέχουν λάθη ή ανακρίβειες. Το πρωτότυπο έγγραφο στη μητρική του γλώσσα πρέπει να θεωρείται η αυθεντική πηγή. Για κρίσιμες πληροφορίες, συνιστάται επαγγελματική ανθρώπινη μετάφραση. Δεν φέρουμε ευθύνη για τυχόν παρεξηγήσεις ή λανθασμένες ερμηνείες που προκύπτουν από τη χρήση αυτής της μετάφρασης.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->