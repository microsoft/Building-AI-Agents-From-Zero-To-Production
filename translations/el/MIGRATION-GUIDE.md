# Οδηγός μετεγκατάστασης — Microsoft Foundry Agent Framework (Ιούλιος 2026)

Αυτός ο οδηγός αντιστοιχίζει την επιφάνεια του SDK για την οποία γράφτηκαν αρχικά τα δείγματα του μαθήματος
στα πακέτα του Microsoft Agent Framework που χρησιμοποιήθηκαν για τη **μετεγκατάσταση του Ιουλίου 2026**. Κάθε αντιστοίχιση και
υπογραφή παρακάτω επαληθεύτηκε τότε μέσω επιθεώρησης των εγκατεστημένων πακέτων
(`agent-framework 1.2.0`, `agent-framework-foundry 1.2.0`).

> **στιγμιότυπο SDK, όχι τρέχουσα αναφορά API.** Η ρίζα `requirements.txt` επιλέγει πλέον νεότερες
> εκδόσεις πακέτων από αυτές της καταγεγραμμένης μετεγκατάστασης. Χρησιμοποιήστε τον οδηγό για το περιβάλλον του μαθήματος και συμβουλευτείτε
> την [τρέχουσα αναφορά ενσωμάτωσης του Foundry](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
> και την [αναφορά παρόχων μοντέλων](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/model-providers/microsoft-foundry)
> πριν ενημερώσετε τις κλήσεις SDK. Τα παρακάτω αποσπάσματα πριν/και μετά είναι ιστορικά παραδείγματα μετεγκατάστασης.

Για το τρέχον μάθημα, εγκαταστήστε τα πακέτα στοιχείων που περιλαμβάνονται στο [requirements.txt](../../requirements.txt).
Συγκεκριμένα, μην μεταφέρετε την παλιά `client.get_toolbox()` κλήση από τον παρακάτω πίνακα:
χρησιμοποιήστε τον [εκτελέσιμο καταναλωτή Toolbox](../../lesson-6-toolbox/toolbox_agent.py).
Για εκδόσεις πόρων agent αντί για τοπικούς agents του framework, συγκρίνετε τα παραδείγματα
[αποθηκευμένων προτροπών και διαχειριζόμενων harness](./lesson-2-agent-development/saved-agents/README.md)
με το [φιλοξενούμενο περιβάλλον εκτέλεσης](./lesson-4-agentdeployment/README.md).

> **Γιατί έχει σημασία:** με τη μετονομασία σε **Microsoft Foundry**, η επιφάνεια του client μετακινήθηκε
> από `agent_framework.azure` (τις παλιές `AzureAI*` κλάσεις) σε **`agent_framework.foundry`**
> (`FoundryChatClient`, `FoundryAgent`). Οι παλιές κλάσεις εργαλείων φιλοξενίας ανώτατου επιπέδου
> (`HostedMCPTool`, `HostedFileSearchTool`, `HostedVectorStoreContent`) καταργήθηκαν· τα φιλοξενούμενα
> εργαλεία δημιουργούνται πλέον **από τον client** μέσω `get_*_tool(...)` εργοστασιακών μεθόδων.

---

## 1. Αντιστοίχιση εισαγωγών και client

| Παλιά (δείγματα μαθήματος) | Νέα (Microsoft Foundry) |
|----------------------|-------------------------|
| `from agent_framework.azure import AzureAIClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework.azure import AzureAIAgentClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework.azure import AzureOpenAIChatClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework import ChatAgent` | `client.as_agent(...)` → επιστρέφει `Agent` |
| `from agent_framework import HostedMCPTool` | `client.get_mcp_tool(...)` |
| `from agent_framework import HostedFileSearchTool, HostedVectorStoreContent` | `client.get_file_search_tool(vector_store_ids=[...])` |
| `from agent_framework import HandoffBuilder` | `from agent_framework.orchestrations import HandoffBuilder` |
| `MCPStreamableHTTPTool` (MCP στην πλευρά του client) | αμετάβλητο — εξακολουθεί να `from agent_framework import MCPStreamableHTTPTool` |

**Μετονομάστηκε η παράμετρος διαπιστευτηρίων:** οι παλιοί clients δέχονταν `async_credential=...`;
`FoundryChatClient` δέχεται `credential=...`.

---

## 2. Επαληθευμένες υπογραφές

```python
FoundryChatClient(
    *, project_endpoint: str | None = None,   # or set AZURE_AI_PROJECT_ENDPOINT
    project_client: AIProjectClient | None = None,
    model: str | None = None,                 # or set the model env var
    credential=None, ...
)

client.as_agent(*, id=None, name=None, description=None, instructions=None,
                tools=None, context_providers=None, middleware=None, ...) -> Agent

client.get_file_search_tool(*, vector_store_ids: list[str],
                            max_num_results: int | None = None, ...)

client.get_mcp_tool(*, name: str, url: str | None = None,
                    approval_mode: "always_require" | "never_require" | dict | None = None,
                    allowed_tools: list[str] | None = None, ...)

client.get_toolbox(name: str, *, version: str | None = None)   # Microsoft Toolbox
client.configure_azure_monitor(enable_sensitive_data: bool = False)  # Observability
```

---

## 3. Πριν / και μετά — ένας agent με φιλοξενούμενο εργαλείο MCP

**Πριν** (`azure-learning-agent.py`):

```python
from azure.identity.aio import AzureCliCredential
from agent_framework import HostedMCPTool
from agent_framework.azure import AzureAIClient

client = AzureAIClient(async_credential=AzureCliCredential())
agent = client.create_agent(
    name="LearningPathAgent",
    instructions=AGENT_INSTRUCTIONS,
    tools=HostedMCPTool(
        name="Microsoft Learn MCP",
        url="https://learn.microsoft.com/api/mcp",
        approval_mode="never_require",
    ),
)
```

**Μετά** (Microsoft Foundry):

```python
from azure.identity.aio import AzureCliCredential
from agent_framework.foundry import FoundryChatClient

client = FoundryChatClient(credential=AzureCliCredential())
agent = client.as_agent(
    name="LearningPathAgent",
    instructions=AGENT_INSTRUCTIONS,
    tools=client.get_mcp_tool(
        name="Microsoft Learn MCP",
        url="https://learn.microsoft.com/api/mcp",
        approval_mode="never_require",
    ),
)
```

---

## 4. Πριν / και μετά — φιλοξενούμενη αναζήτηση αρχείων (χώρος διανυσμάτων)

**Πριν** (`employee-search-agent.py`):

```python
from agent_framework import ChatAgent, HostedFileSearchTool, HostedVectorStoreContent
from agent_framework.azure import AzureAIAgentClient

file_search_tool = HostedFileSearchTool(
    inputs=[HostedVectorStoreContent(vector_store_id=os.environ["VECTOR_STORE_ID"])]
)
agent = ChatAgent(
    chat_client=AzureAIAgentClient(async_credential=AzureCliCredential()),
    instructions="...",
    tools=[file_search_tool],
)
```

**Μετά**:

```python
from agent_framework.foundry import FoundryChatClient

client = FoundryChatClient(credential=AzureCliCredential())
agent = client.as_agent(
    instructions="...",
    tools=[client.get_file_search_tool(vector_store_ids=[os.environ["VECTOR_STORE_ID"]])],
)
```

---

## 5. Καταργημένο ασύγχρονο μοτίβο

**Πριν** (`learning-recommendation-agent.py`):

```python
asyncio.get_event_loop().run_until_complete(learn_mcp_tool.connect())
```

`asyncio.get_event_loop()` έχει καταργηθεί. Προτιμήστε το φιλοξενούμενο `client.get_mcp_tool(...)`
(χωρίς μη αυτόματη σύνδεση), ή, αν πρέπει να χρησιμοποιήσετε το MCP στην πλευρά του client `MCPStreamableHTTPTool`, τυλίξτε το
σε `asyncio.run(...)` ή σε ένα περιβάλλον `async with` .

---

## 6. Προηγμένες δυνατότητες κατά τη μετεγκατάσταση

| Δυνατότητα | Εισαγωγή |
|-----------|--------|
| **Microsoft Toolbox** | `client.get_toolbox("<name>")`, `from agent_framework.foundry import select_toolbox_tools, FoundryHostedToolType` |
| **Foundry Memory** | `from agent_framework.foundry import FoundryMemoryProvider` |
| **Παρατηρησιμότητα / αξιολόγηση** | `client.configure_azure_monitor()`, `from agent_framework.foundry import FoundryEvals, evaluate_traces` |
| **Foundry Local** | `from agent_framework.foundry import FoundryLocalClient` |
| **A2A** | `agent-framework-a2a` (`import agent_framework.a2a`) |
| **Περιβάλλον εκτέλεσης φιλοξενούμενων agent** | `agent-framework-foundry-hosting`, `azure.ai.agentserver` |

> **Σημείωση.** Αυτά τα αποσπάσματα επαληθεύτηκαν ως προς τις εισαγωγές και τις υπογραφές με τα παραπάνω πακέτα του Ιουλίου 2026.
> Η εκτέλεση από άκρο σε άκρο απαιτεί επίσης ένα έργο Microsoft Foundry, ένα αναπτυγμένο μοντέλο συνομιλίας
> και (για αναζήτηση αρχείων) έναν συμπληρωμένο χώρο διανυσμάτων.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Αποποίηση ευθυνών**:
Αυτό το έγγραφο έχει μεταφραστεί χρησιμοποιώντας την υπηρεσία μετάφρασης με τεχνητή νοημοσύνη [Co-op Translator](https://github.com/Azure/co-op-translator). Ενώ επιδιώκουμε την ακρίβεια, παρακαλούμε να έχετε υπόψη ότι οι αυτοματοποιημένες μεταφράσεις ενδέχεται να περιέχουν λάθη ή ανακρίβειες. Το πρωτότυπο έγγραφο στη μητρική του γλώσσα πρέπει να θεωρείται η αυθεντική πηγή. Για κρίσιμες πληροφορίες, συνιστάται επαγγελματική ανθρώπινη μετάφραση. Δεν φέρουμε ευθύνη για τυχόν παρεξηγήσεις ή λανθασμένες ερμηνείες που προκύπτουν από τη χρήση αυτής της μετάφρασης.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->