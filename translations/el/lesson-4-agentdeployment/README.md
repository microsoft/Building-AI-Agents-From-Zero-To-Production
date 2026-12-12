# Μάθημα 4: Ανάπτυξη agent με Microsoft Foundry Hosted Agents + ChatKit

Σε αυτό το μάθημα παρουσιάζεται πώς να αναπτύξετε έναν agent που χρησιμοποιεί εργαλεία στο Microsoft Foundry ως φιλοξενούμενο agent και να δημιουργήσετε ένα frontend βασισμένο στο ChatKit για την επικοινωνία μαζί του.

## Αρχιτεκτονική

Ο φιλοξενούμενος agent είναι ένας **μοναδικός `DevOnboardingAgent`** (που εκτελείται στο `gpt-5.1`) και απαντά σε ερωτήσεις σχετικά με την ένταξη νέων προγραμματιστών, χρησιμοποιώντας δύο φιλοξενούμενα εργαλεία: ένα **File Search** εργαλείο στο διανυσματικό χώρο αποθήκευσης καταλόγου εργαζομένων και το εργαλείο **Microsoft Learn MCP** . Ένα frontend React με ChatKit επικοινωνεί με ένα backend FastAPI, το οποίο καλεί τον agent μέσω του **Responses API**.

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
   (Το North Central US είναι το παράδειγμα του μαθήματος· ελέγξτε την [τρέχουσα διαθεσιμότητα](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents))
2. **Azure CLI** με έγκυρη σύνδεση (`az login`)
3. **Azure Developer CLI** (`azd`) με την επέκταση Microsoft Foundry για την προτεινόμενη ανάπτυξη
4. **Python 3.13** για το φιλοξενούμενο περιβάλλον εκτέλεσης (Το ChatKit υποστηρίζει επίσης Python 3.12), καθώς και **Node.js 22.12+** για το Vite
5. Ένα `gpt-5.1` ανάπτυξη και ένας διανυσματικός χώρος αποθήκευσης καταλόγου εργαζομένων **στο ίδιο έργο**. Χρησιμοποιήστε το [σενάριο ρύθμισης του διανυσματικού χώρου αποθήκευσης του μαθήματος](../../../setup_vector_store.py) αν χρειάζεται.
6. Ο **ρόλος Foundry Project Manager** για την ανάπτυξη, καθώς και κατάλληλη πρόσβαση στο μοντέλο και στα εργαλεία για την ταυτότητα του agent. Δείτε τις [permissions hosted agent](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-permissions).

## Γρήγορη εκκίνηση

> **Γιατί hosted agent?** Ένας prompt agent επιτρέπει στο Foundry να εκτελεί μια διαμόρφωση μοντέλου, οδηγιών
> και υποστηριζόμενων εργαλείων· ένας hosted agent εκτελεί τον δικό σας κώδικα και framework.
> Σε αυτό το μάθημα διατηρείτε τον έλεγχο της ενορχήστρωσης του Microsoft Agent Framework, των εξαρτήσεων και των μελλοντικών
> παραδόσεων ελέγχου, ενώ το Foundry διαχειρίζεται τη φιλοξενία.
> Η ανάπτυξη που ακολουθεί ξεκινά με έναν agent ένταξης νέων χρηστών που χρησιμοποιεί ένα εργαλείο, όχι με την πλήρη ροή εργασίας πολλών agent
> των Μαθημάτων 2–3.
> Δείτε ξανά την ενότητα [Επιλογή τύπου agent στο Μάθημα 1](../lesson-1-agent-design/README.md#choosing-an-agent-type)
> προτού επιλέξετε περιβάλλον εκτέλεσης για το δικό σας σενάριο.

### 1. Ρύθμιση μεταβλητών περιβάλλοντος

```bash
cd lesson-4-agentdeployment
cp .env.example .env
# Set AZURE_AI_PROJECT_ENDPOINT, VECTOR_STORE_ID and the actual MODEL_DEPLOYMENT name.
```

### 2. Ανάπτυξη του hosted agent

**Επιλογή A: Ανάπτυξη του πηγαίου κώδικα με `azd` (συνιστάται· δεν απαιτούνται Docker ή registry).** Ξεκινήστε από το
`lesson-4-agentdeployment`. Το manifest χρησιμοποιεί το υπάρχον έργο και μοντέλο· μην προμηθεύεστε
νέο έργο μόνο και μόνο για να εκτελέσετε αυτό το δείγμα. Με την `azd` 1.40.2 και την `azure.ai.agents` 1.3.1
επέκταση, ένα μη διαδραστικό Python scaffold ορίζει από προεπιλογή ανάπτυξη κώδικα. Εδώ το πρότυπο
την επιλέγει ήδη: `codeConfiguration` καθορίζει Python 3.13 και `main.py`. `azd deploy` ανεβάζει
τον πηγαίο κώδικα για απομακρυσμένη δημιουργία· δεν **δημιουργεί** το παρακείμενο Dockerfile. Το
[`.agentignore`](../../../lesson-4-agentdeployment/hosted-agent/.agentignore) της υπηρεσίας εξαιρεί το εικονικό περιβάλλον, τα `.env` αρχεία και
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
αρχικοποιημένο αντίγραφο. Χρησιμοποιήστε το **αναγνωριστικό πόρου** του έργου για το `--project-id`, όχι το τελικό σημείο API HTTPS του.
Η ανάπτυξη διαβάζει το `azd` περιβάλλον, **όχι** το μάθημά σας `.env`. Το Foundry εισάγει τις τιμές, ενώ `FOUNDRY_PROJECT_ENDPOINT`;
το manifest παρέχει τις τιμές μοντέλου και διανυσματικού χώρου αποθήκευσης. Περιμένετε μέχρι η δική σας έκδοση να αναφέρει
**ενεργή**, και, στη συνέχεια, ορίστε το `HOSTED_AGENT_NAME` στο μάθημα `.env` στο **όνομα του ανεπτυγμένου agent**
από το `show`. Αν χρησιμοποιήσετε το όνομα agent κάποιου άλλου, θα δημιουργήσετε μια έκδοση του δικού του agent.
Για να ελέγξετε το τελικό σημείο, τα αρχεία συνεδρίας και τα αρχεία καταγραφής, δείτε την ενότητα [Λειτουργία ανεπτυγμένου hosted
agent](../lesson-5-hosted-agents-production/README.md#operate-a-deployed-hosted-agent).
Δείτε [τη φιλοξενία με το Agent Framework](https://learn.microsoft.com/azure/foundry/how-to/develop/framework-hosted-agents).

**Επιλογή B: Καταχώριση δικού σας κοντέινερ Linux.** Χρησιμοποιήστε ένα υπάρχον registry. Χρειάζεστε δικαιώματα push
και η διαχειριζόμενη ταυτότητα του έργου Foundry χρειάζεται **AcrPull** (ή **Container Registry Repository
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

### 3. Εκκίνηση του backend ChatKit

Σε ένα **νέο τερματικό στη ρίζα του αποθετηρίου**:

```bash
cd lesson-4-agentdeployment/chatkit-server
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

Ο διακομιστής φορτώνει το `../.env`. Επισκεφθείτε το `http://127.0.0.1:8001/health` για να ελέγξετε την τοπική ετοιμότητα
χωρίς να καλέσετε το Foundry. Χρησιμοποιεί την ταυτότητα προγραμματιστή σας και την προεπιλεγμένη έκδοση του ονομασμένου agent
όταν στέλνετε ένα μήνυμα. Το ChatKit διατηρεί το δικό του τοπικό ιστορικό SQLite και στέλνει τα πρόσφατα μηνύματα
σε κάθε σειρά συνομιλίας.

### 4. Εκκίνηση του frontend ChatKit

Σε ένα άλλο **νέο τερματικό στη ρίζα του αποθετηρίου**:

```bash
cd lesson-4-agentdeployment/chatkit-server/frontend
npm ci
npm run dev
```

Ανοίξτε το `http://localhost:3000`. Το Vite προωθεί `/chatkit` στο `127.0.0.1:8001`· αν αλλάξετε τη θύρα του
backend, ορίστε το `BACKEND_URL` κατά την εκκίνηση του Vite. Και οι δύο διακομιστές είναι **τοπικές επιδείξεις για έναν χρήστη**.
Μην εκθέτετε τον proxy ή το backend σε άλλους χρήστες. Για παραγωγική χρήση απαιτούνται έλεγχος ταυτότητας, περιβάλλον χρήστη ειδικό για τον χρήστη,
διαδρομή same-origin `/chatkit` και καταχωρισμένο δημόσιο `VITE_CHATKIT_API_DOMAIN_KEY`
κατά τη δημιουργία του frontend. Το πρόγραμμα περιήγησης χρειάζεται επίσης πρόσβαση στο CDN του OpenAI ChatKit.

### 5. Δοκιμή της εφαρμογής

Ανοίξτε το `http://localhost:3000` στο πρόγραμμα περιήγησής σας και δοκιμάστε τα παρακάτω ερωτήματα:

**Αναζήτηση εργαζομένων:**
- «Μόλις ξεκίνησα εδώ! Έχει εργαστεί κανείς στη Microsoft;»
- «Ποιος έχει εμπειρία με το Azure Functions;»

**Εκπαιδευτικοί πόροι:**
- «Δημιούργησε ένα πρόγραμμα εκμάθησης για το Kubernetes»
- «Ποιες πιστοποιήσεις θα πρέπει να επιδιώξω για αρχιτεκτονική cloud;»

**Βοήθεια στον προγραμματισμό:**
- «Βοήθησέ με να γράψω κώδικα Python για σύνδεση με το CosmosDB»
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

## Ο agent και τα εργαλεία του

Ο hosted agent είναι ένας **μεμονωμένος agent** (`DevOnboardingAgent`, ο οποίος ορίζεται στο `hosted-agent/main.py`) και καλύπτει τρεις τομείς ένταξης νέων χρηστών. Αντί να ενορχηστρώνει ξεχωριστούς sub-agent, εκθέτει κάθε δυνατότητα ως εργαλείο (ή βασίζεται απευθείας στο μοντέλο):

| Δυνατότητα | Τρόπος υλοποίησης | Εργαλείο |
|-----------|------------------|------|
| **Αναζήτηση εργαζομένων και συνδέσεις** | File Search που φιλοξενείται στο Foundry, στον διανυσματικό χώρο αποθήκευσης καταλόγου εργαζομένων | `client.get_file_search_tool(vector_store_ids=[...])` |
| **Μάθηση και κατάρτιση** | Διακομιστής Microsoft Learn MCP (φιλοξενούμενο εργαλείο MCP) | `client.get_mcp_tool(url="https://learn.microsoft.com/api/mcp")` |
| **Βοήθεια στον προγραμματισμό** | Υλοποιείται απευθείας από το `gpt-5.1` μοντέλο — χωρίς εξωτερικό εργαλείο | — |

Ο agent δημιουργείται με `Agent(client=client, ...)` και εξυπηρετείται στη θύρα 8088 με
`ResponsesHostServer(agent).run()`. Ο προσαρμογέας φιλοξενίας διαχειρίζεται το ιστορικό Responses· ο εσωτερικός client μοντέλου
δεν αποθηκεύει επίσης ένα διπλότυπο ιστορικό συνομιλίας.

> **Σημείωση σχεδιασμού.** Σε προηγούμενα προσχέδια αυτού του μαθήματος χρησιμοποιούνταν μια `HandoffBuilder` ροή εργασίας πολλών agent (Διαλογή → ειδικοί). Η έκδοση του μαθήματος χρησιμοποιεί έναν agent με εργαλεία, που είναι απλούστερος στην ανάπτυξη και τη συλλογιστική για ερωταπαντήσεις τύπου ένταξης νέων χρηστών. Για παράδειγμα ενορχήστρωσης πολλών agent και παραδόσεων ελέγχου, δείτε τα Μαθήματα 2 και 3.

## Δοκιμή καπνού του hosted agent (Πύλη CI)

Η «επιτυχής» ανάπτυξη ενός hosted agent αποδεικνύει μόνο ότι το επίπεδο ελέγχου αποδέχτηκε τον
ορισμό — δεν **αποδεικνύει** ότι ο agent απαντά πραγματικά. Μια εξάρτηση που λείπει,
λανθασμένη δρομολόγηση μοντέλου ή ληγμένη σύνδεση μπορεί να αφήσει έναν agent που φαίνεται ενεργός αλλά δεν αποκρίνεται.

Σε αυτό το μάθημα παρέχεται μια ελαφριά **δοκιμή καπνού** που λειτουργεί ως γρήγορη και οικονομική πύλη μετά την ανάπτυξη
. Χρησιμοποιεί το [AI Smoke Test](https://github.com/marketplace/actions/ai-smoke-test)
GitHub Action για POST ερωτημάτων στον agent μέσω του τελικού σημείου Foundry **Responses** και επαληθεύει το κείμενο που επιστρέφεται.
(`POST {project_endpoint}/agents/{agent_name}/endpoint/protocols/openai/responses`)
Εντοπίζει μέσα σε λίγα δευτερόλεπτα προβληματικές αναπτύξεις, παλινδρομήσεις ελέγχου ταυτότητας,
αποκλίσεις από το system prompt και προβλήματα στη διαχείριση νημάτων συνομιλίας.

> Οι δοκιμές καπνού **δεν είναι** υποκατάστατο των πλήρων αξιολογήσεων στο
> [Μάθημα 3](../lesson-3-agent-evals/README.md) — είναι συμπληρωματικές. Οι δοκιμές καπνού απαντούν στο ερώτημα
> αν *"ο agent είναι προσβάσιμος, αποκρίνεται και ακολουθεί βασικές προσδοκίες για τα prompts?"*;
> ενώ οι αξιολογήσεις απαντούν στο ερώτημα *"πόσο καλή είναι η απάντηση?"*. Εκτελείτε αυτήν την οικονομική πύλη σε κάθε ανάπτυξη.

### Τι ελέγχεται

Ο κατάλογος βρίσκεται στο [`hosted-agent/tests/smoke-tests.json`](../../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json)
και δοκιμάζει τους τρεις τομείς του agent, καθώς και τη συμμόρφωση με τα prompts και τη διαχείριση νημάτων πολλών σειρών:

| Δοκιμή | Τι επαληθεύει |
|------|------------------|
| `reachability` | Ο agent αποκρίνεται με μη κενό κείμενο εντός θέματος |
| `employee-search` | Ο τομέας αναζήτησης αρχείων επιστρέφει έγκυρη `200` (απάντηση που βασίζεται σε δεδομένα) |
| `learning-path` | Ο τομέας μάθησης επαναλαμβάνει το θέμα και δίνει απάντηση σε μορφή μαθησιακής διαδρομής |
| `coding-assistance` | Ο τομέας προγραμματισμού επιστρέφει απάντηση Python που μοιάζει με κώδικα |
| `prompt-adherence-offtopic` | Η απάντηση αποφεύγει συγκεκριμένους όρους συνταγής για κέικ· αυτό είναι υποκατάστατος δείκτης, όχι αξιολόγηση ποιότητας |
| `threading-turn-1/2` | Η κατάσταση της συνομιλίας διατηρείται μεταξύ σειρών μέσω του `previous_response_id` |

### Εκτέλεση στο CI

Η [ροή εργασίας επικύρωσης του μαθήματος Foundry](../../../.github/workflows/smoke-test-hosted-agent.yml)
ελέγχει τη συμπεριφορά Python, τις δομές του frontend, τη συσκευασία της ανάπτυξης και την τεκμηρίωση χωρίς λογαριασμό
Azure. Δείτε την ενότητα [Επικύρωση των δειγμάτων](../README.md#validate-the-samples) για τις τοπικές εντολές.
Η δοκιμή καπνού που συνδέεται με το Azure είναι ξεχωριστή: στις Actions, επιλέξτε **Επικύρωση μαθήματος Foundry → Εκτέλεση
ροής εργασίας** στο `main`, επιλέξτε το `hosted` και υποδείξτε έναν υπάρχοντα agent. Στέλνει prompts με χρέωση·
δεν αναπτύσσει πόρους.

Διαμορφώστε αυτές τις **μεταβλητές** και τα **μυστικά** του αποθετηρίου για την εργασία δοκιμής καπνού:

| Τύπος | Όνομα | Τιμή |
|------|------|-------|
| Μεταβλητή | `FOUNDRY_PROJECT_ENDPOINT` | `https://<account>.services.ai.azure.com/api/projects/<project>` |
| Μεταβλητή | `HOSTED_AGENT_NAME` | Όνομα του ανεπτυγμένου agent (π.χ. `dev-onboarding` — πρέπει να ταιριάζει με την ανάπτυξή σας) |
| Μυστικό | `AZURE_CLIENT_ID` / `AZURE_TENANT_ID` / `AZURE_SUBSCRIPTION_ID` | Ομοσπονδιακή ταυτότητα OIDC για `azure/login` |

Η ταυτότητα του runner χρειάζεται τον ρόλο **Foundry User** στο εύρος **του έργου Foundry** για τις λειτουργίες Responses και συνομιλιών αυτού του
δείγματος. Παλαιότερα ο ρόλος αυτός ονομαζόταν **Azure AI User**;
το αναγνωριστικό ρόλου παραμένει αμετάβλητο. Χρησιμοποιήστε το αναγνωριστικό ρόλου κατά τη σταδιακή μετονομασία:

```bash
az role assignment create \
  --assignee <object-id-or-appId-of-runner-identity> \
  --role "53ca6127-db72-4b80-b1b0-d745d6d5456d" \
  --scope "/subscriptions/<sub>/resourceGroups/<rg>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>"
```

### Τοπική εκτέλεση

Μπορείτε να εκτελέσετε τον ίδιο κατάλογο πριν από την αποστολή. Αποκτήστε ένα διακριτικό data-plane με εύρος
`https://ai.azure.com/` και κατευθύνετε τον runner στην ανάπτυξή σας:

```bash
# From the course repo root; the runner can obtain a token from your active az login.
git clone --branch v1.0.1 --depth 1 https://github.com/JFolberth/ai-smoketest
python ai-smoketest/scripts/smoke-tests.py \
  --project-endpoint "https://<account>.services.ai.azure.com/api/projects/<project>" \
  --agent-name dev-onboarding \
  --tests-file lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json
```

Κωδικοί εξόδου: `0` όλα πέρασαν, `1` απέτυχε ένας ισχυρισμός, `2` σφάλμα runner (εσφαλμένος κατάλογος / διακριτικό).

## Τι επικυρώνεται

Έλεγχος στις 10 Δεκεμβρίου 2026 σε προσωρινό έργο Microsoft Foundry με ανάπτυξη `gpt-5.1` .

| Βήμα | Αποτέλεσμα |
|------|--------|
| `setup_vector_store.py` περιμένει την ευρετηρίαση και έπειτα ο agent απαντά σε ερωτήσεις για τον κατάλογο εργαζομένων | Εκτελέστηκε ζωντανά |
| Εκτέλεση hosted agent τοπικά: τεκμηριωμένη απάντηση καταλόγου και απάντηση προγραμματισμού | Εκτελέστηκε ζωντανά |
| Ανάπτυξη πηγαίου κώδικα με την Επιλογή A, `show`, `doctor`, δύο κλήσεις σε μία συνεδρία που ανακαλούν την πρώτη σειρά | Εκτέλεση ζωντανά με παλαιότερη έκδοση της επέκτασης `azure.ai.agents` επέκταση (beta.22) και ξανά με την `azd` 1.40.2 και `azure.ai.agents` 1.3.1 |
| Περιπτώσεις δοκιμής καπνού στο `hosted-agent/tests/smoke-tests.json` για τον ανεπτυγμένο agent | Η πρώτη εκτέλεση πέρασε 6 από τις 7 δοκιμές, επειδή ο agent απάντησε σε ένα αίτημα εκτός θέματος. Οι οδηγίες πεδίου εφαρμογής στο `main.py` βελτιώθηκαν και η επανάληψη πέρασε έπειτα 7 από τις 7 δοκιμές και στις δύο αλυσίδες εργαλείων |
| Backend ChatKit με τον ανεπτυγμένο agent: απάντηση σε ροή, επανάληψη συνομιλίας μετά από επανεκκίνηση | Εκτελέστηκε ζωντανά μόνο με την παλαιότερη έκδοση της επέκτασης. Το frontend δημιουργήθηκε, αλλά δεν δοκιμάστηκε μέσω προγράμματος περιήγησης |
| `azd ai agent delete --force` | Εκτελέστηκε ζωντανά· ο agent και οι εκδόσεις του καταργήθηκαν |
| Δοκιμές εκτός σύνδεσης (`hosted-agent` 2, `chatkit-server` 4), κατασκευή κοντέινερ και `/readiness` έλεγχος | Οι δοκιμές και η κατασκευή κοντέινερ περνούν τοπικά· `/readiness` ο έλεγχος επιστρέφει HTTP 200 και ο έλεγχος υγείας του Docker περνά. Αυτά έχουν διαμορφωθεί ως έλεγχοι CI για pull request· η αναθεωρημένη ροή εργασιών δεν έχει εκτελεστεί ακόμη στο GitHub |

**Δεν εκτελέστηκε:** Επιλογή B (`deploy.py` ώθηση στο δικό σας μητρώο και καταχώριση της εικόνας), το
χειροκίνητο smoke job του GitHub Actions και η κατασκευή κοντέινερ CI που φιλοξενείται στο GitHub.

## Αντιμετώπιση προβλημάτων

### Ο agent δεν αποκρίνεται
- Βεβαιωθείτε ότι ο φιλοξενούμενος agent έχει αναπτυχθεί και εκτελείται στο Microsoft Foundry
- Ελέγξτε ότι `HOSTED_AGENT_NAME` αντιστοιχεί στην ανάπτυξή σας και ότι μια έκδοση κυκλοφορίας είναι **ενεργή**

### Σφάλματα διανυσματικού χώρου αποθήκευσης
- Βεβαιωθείτε ότι `VECTOR_STORE_ID` έχει οριστεί σωστά
- Βεβαιωθείτε ότι ο διανυσματικός χώρος αποθήκευσης περιέχει τα δεδομένα των υπαλλήλων

### Σφάλματα ελέγχου ταυτότητας
- Εκτελέστε `az login` για να ανανεώσετε τα διαπιστευτήρια
- Βεβαιωθείτε ότι έχετε πρόσβαση στο έργο Microsoft Foundry

## Πόροι

- [Φιλοξενούμενοι agents του Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [Παραδείγματα αυτοφιλοξενούμενης ανάπτυξης του OpenAI ChatKit](https://github.com/openai/openai-chatkit-advanced-samples)
- [Azure Developer CLI](https://learn.microsoft.com/en-us/azure/developer/azure-developer-cli/overview)
- [Ενέργεια GitHub για δοκιμή καπνού AI](https://github.com/marketplace/actions/ai-smoke-test)
- [Δοκιμή καπνού των Microsoft Foundry Agents με το GitHub Actions (ιστολόγιο)](https://techcommunity.microsoft.com/blog/azuredevcommunityblog/smoke-test-microsoft-foundry-agents-with-github-actions/4531912)
- [Επισκόπηση του Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Agents προτροπών στο Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Χρήση του πλαισίου Microsoft Copilot με agents προτροπών (προεπισκόπηση)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Ανακοίνωση του πλαισίου Microsoft Copilot και ανθεκτικότητα φιλοξενούμενων agents](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agents που υποστηρίζονται από το πλαίσιο Microsoft Copilot στο Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Σύγκριση δηλωτικών agents και agents προσαρμοσμένης μηχανής για το Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Ενοποίηση του Microsoft Agent Framework με το Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Έλεγχος πρόσβασης βάσει ρόλων στο Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

## Επόμενα βήματα

Για έναν **ειδικό δοκιμαστικό agent**, εκτελέστε `azd ai agent show --output json` στο αρχικοποιημένο αντίγραφο
και επιβεβαιώστε το όνομα πριν από την εκτέλεση `azd ai agent delete --force`. Αυτό διαγράφει **όλες τις εκδόσεις**
και τερματίζει τις συνεδρίες του agent. Αφαιρέστε τυχόν δοκιμαστικές συνομιλίες και το employee-directory
διανυσματικό αποθετήριο **και το ξεχωριστά μεταφορτωμένο αρχείο προέλευσής του** μόνο αν τα δημιουργήσατε για αυτή την άσκηση.
Διαγράψτε τυχόν εικόνες που δημιουργήσατε. Διαγράψτε μια αποκλειστική εργαστηριακή
ομάδα πόρων μόνο αφού επιβεβαιώσετε ότι δεν περιέχει κοινόχρηστα έργα, μοντέλα ή δεδομένα. Διακόψτε τους
τοπικούς διακομιστές και διαγράψτε `chatkit-server/chatkit_onboarding.db` αν δεν χρειάζεστε πλέον το απομαγνητοφωνημένο περιεχόμενό του.

Ο agent σας εκτελείται σε υποδομή που διαχειρίζεται η Microsoft. Για να τον θέσετε σε παραγωγή για επιχειρήσεις —
ελέγχοντας πού αποθηκεύονται τα δεδομένα του (κυριαρχία δεδομένων, ιδιωτική δικτύωση και χρήση των δικών σας υπηρεσιών Azure
Cosmos DB / Storage / AI Search) και διακυβέρνηση των εργαλείων του — συνεχίστε με το
**[Μάθημα 5: Φιλοξενούμενοι agents για παραγωγή](../lesson-5-hosted-agents-production/README.md)**, το οποίο
εξηγεί την κρίσιμη διαφορά ανάμεσα στους **Hosted Agents** και στους **Capability Hosts.**.

Αφού αναπτυχθεί ο agent, μπορείτε επίσης να [τον εκτελείτε βάσει προγράμματος με ρουτίνες](../lesson-10-routines/README.md)
(σε προεπισκόπηση) και να [τον παρακολουθείτε σε περιβάλλον παραγωγής](../lesson-12-production-monitoring/README.md).
Για να ελέγχετε τις αλλαγές με δοκιμές καπνού και αξιολογήσεις και στη συνέχεια να προωθείτε μια δοκιμασμένη έκδοση, δείτε το
[Μάθημα 13: CI/CD για agents](../lesson-13-agent-cicd/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Αποποίηση ευθυνών**:
Αυτό το έγγραφο έχει μεταφραστεί χρησιμοποιώντας την υπηρεσία μετάφρασης με τεχνητή νοημοσύνη [Co-op Translator](https://github.com/Azure/co-op-translator). Ενώ επιδιώκουμε την ακρίβεια, παρακαλούμε να έχετε υπόψη ότι οι αυτοματοποιημένες μεταφράσεις ενδέχεται να περιέχουν λάθη ή ανακρίβειες. Το πρωτότυπο έγγραφο στη μητρική του γλώσσα πρέπει να θεωρείται η αυθεντική πηγή. Για κρίσιμες πληροφορίες, συνιστάται επαγγελματική ανθρώπινη μετάφραση. Δεν φέρουμε ευθύνη για τυχόν παρεξηγήσεις ή λανθασμένες ερμηνείες που προκύπτουν από τη χρήση αυτής της μετάφρασης.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->