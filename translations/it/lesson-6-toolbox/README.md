# Lezione 6&#58; Microsoft Toolbox — strumenti governati per gli agenti

Di [Lezione 5](../lesson-5-hosted-agents-production/README.md) il tuo agente ospitato viene eseguito in
produzione con l&#39;archiviazione e il livello di governance di cui la tua organizzazione ha bisogno&#46; Ma ripensa all&#39;agente della
Lezione 4&#58; ogni strumento era **codificato direttamente** in `main.py` — l&#39;URL MCP di Microsoft Learn, l&#39;archivio vettoriale di ricerca dei file e così via&#46; Funziona per un agente&#46; Ma
l&#39;archivio vettoriale di ricerca dei file e così via&#46; Funziona per un agente&#46; Ma **non** scala a
un&#39;organizzazione con decine di agenti e team&#46;

Questa lezione presenta **Microsoft Toolbox**: il modo in cui Foundry consente di definire un insieme selezionato di
strumenti **una volta**, gestirli **in modo centralizzato**, e renderli disponibili a qualsiasi agente tramite un **unico
endpoint governato**. Il [servizio Toolbox è generalmente disponibile](https://devblogs.microsoft.com/foundry/whats-new-in-microsoft-foundry-july-august-2026/);
i singoli strumenti e le integrazioni client possono avere uno stato di rilascio diverso&#46;

## Obiettivi di apprendimento

Al termine di questa lezione sarai in grado di&#58;

- Spiegare il problema della proliferazione degli strumenti che Toolbox risolve&#46;
- Descrivere come creare, individuare, usare e governare gli strumenti Toolbox&#46;
- **Creare** una versione di toolbox con Foundry SDK&#46;
- **Usare** un toolbox da un agente locale di Microsoft Agent Framework tramite un unico endpoint MCP&#46;
- Usare **il controllo delle versioni** per distribuire modifiche agli strumenti senza modificare il codice dell&#39;agente né ridistribuirlo&#46;
- Applicare **la governance**: RBAC, inserimento delle credenziali e criteri di protezione (RAI) &#46;

---

## Prerequisiti

1. Aver completato [la lezione 4](../lesson-4-agentdeployment/README.md) e, idealmente,
   [la lezione 5](../lesson-5-hosted-agents-production/README.md).
2. Un progetto **Microsoft Foundry** con l&#39;autorizzazione per creare e gestire risorse toolbox&#46;
3. **Azure CLI** con autenticazione&#58; `az login`&#46; L&#39;esempio richiede token usando
   `https://ai.azure.com/.default` la tua identità di sviluppatore&#46;
4. **Python 3.12+** con le dipendenze del corso installate (`python -m pip install -r requirements.txt`
   dalla radice del repository).
5. Una distribuzione del modello (ad esempio `gpt-5.1`)&#46; Nella directory radice `.env`, imposta `FOUNDRY_PROJECT_ENDPOINT`
   sull&#39;endpoint del tuo progetto e `FOUNDRY_MODEL` sul **nome della distribuzione**.

---

## 1&#46; Il problema&#58; la proliferazione degli strumenti

Un singolo agente può dipendere da molti strumenti — API REST, server MCP, connettori e flussi — ciascuno
con il proprio modello di autenticazione e il team responsabile&#46; Quando l&#39;utilizzo si estende a tutta un&#39;organizzazione&#58;

- I team **reimplementano gli stessi strumenti** in modo indipendente&#46;
- **Le credenziali vengono duplicate** tra agenti e repository&#46;
- **La governance diventa incoerente** — ogni agente applica (o dimentica) da solo i criteri&#46;
- C&#39;è **poca visibilità** sugli strumenti esistenti o su chi li usa&#46;

Gli sviluppatori si bloccano — non perché i modelli non siano capaci, ma perché **l&#39;integrazione degli strumenti diventa
il collo di bottiglia**.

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

Le aziende dispongono già dell&#39;infrastruttura&#58; gateway, archivi di credenziali, criteri e osservabilità&#46;
Ciò che mancava era un&#39;esperienza per gli sviluppatori che riunisse tutto in qualcosa di **riutilizzabile,
individuabile e governato per impostazione predefinita**. Ecco Toolbox&#46;

---

## 2&#46; Che cos&#39;è un Toolbox

Un **Toolbox** è una **risorsa gestita di Foundry**. Definisci una volta un insieme selezionato di strumenti, li gestisci
in modo centralizzato in Foundry e li esponi tramite **un unico endpoint compatibile con MCP** che qualsiasi
agente può usare&#46; In fase di esecuzione la piattaforma gestisce **l&#39;inserimento delle credenziali, il rinnovo dei token e
l&#39;applicazione dei criteri aziendali**.

Poiché un toolbox è una risorsa gestita, puoi aggiungere, rimuovere o riconfigurare strumenti **senza
modificare il codice dell&#39;agente** — l&#39;agente si connette sempre allo stesso endpoint&#46;

La [panoramica di Toolbox](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/toolbox-overview)
descrive quattro modi di lavorare con gli strumenti&#58;

| Funzione | Cosa consente |
|--------|-----------------|
| **Creazione** | Selezionare gli strumenti, configurarne le connessioni e pubblicare una versione&#46; |
| **Individuazione** | Usare la ricerca degli strumenti per trovare quelli pertinenti, senza elencare tutte le definizioni in ogni richiesta al modello&#46; |
| **Utilizzo** | Connettere un agente a un unico endpoint compatibile con MCP per individuare e chiamare gli strumenti&#46; |
| **Governance** | Gestire centralmente l&#39;accesso, i criteri e la promozione delle versioni&#46; |

La superficie di utilizzo è **aperta**: qualsiasi runtime o client compatibile con MCP può usare un toolbox&#58;
Microsoft Agent Framework, LangGraph, GitHub Copilot, Claude Code, Microsoft Copilot Studio o
codice personalizzato&#46;

I toolbox sono condivisi tra i diversi tipi di agenti e non sono riservati agli agenti ospitati&#46;
Un agente basato su prompt che usa l&#39;harness Microsoft Copilot **(anteprima)** può chiamare un toolbox, ma la sua
identità di istanza richiede il ruolo **Foundry User** nel progetto, separatamente dal ruolo assegnato al tuo utente&#46;
Assegna questo ruolo solo dopo aver creato l&#39;agente; consulta i
[prerequisiti dell&#39;identità dell&#39;harness](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness#prerequisites).

### Tipi di strumenti che un toolbox può contenere

Ricerca sul Web · MCP · Azure AI Search · Code Interpreter · File Search · OpenAPI · **da agente ad agente
(A2A)** · Fabric IQ · Tool Search · Work IQ · Browser Automation · riferimenti a skill (anteprima), oltre a un criterio di
**protezione (RAI) applicato** al livello del toolbox&#46;

> **Suggerimento:** Usa nomi distinti e descrizioni chiare, così il modello può distinguere strumenti simili&#46;
> Consulta la [guida di toolbox](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/toolbox)
> per informazioni sul supporto per strumenti, aree geografiche, modelli e client&#46;

---

## 3&#46; Creare un toolbox

Con il `azure-ai-projects` pacchetto `project.toolboxes.create_version` usa
e una classe di strumenti specifica per toolbox&#46; L&#39;esempio seguente pubblica una versione che include la ricerca in sola lettura nella documentazione di
Microsoft Learn&#46; **L&#39;esecuzione scrive nel progetto Foundry**. Se hai già
un toolbox, salta questo passaggio e usa il relativo endpoint per i consumer&#46;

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

Il server MCP pubblico di Learn non richiede credenziali per il servizio downstream&#46; Per un server protetto,
configura una connessione Foundry **e fai riferimento al relativo** ; non inserire una chiave API `project_connection_id`nel tuo agente&#46; Puoi anche gestire i toolbox con l&#39;API REST,
oppure con Foundry Toolkit&#46; `azd`4&#46; Usare un toolbox dal proprio agente

---

## Un toolbox espone un

endpoint MCP **Esistono due modalità&#58;**. Ruolo

| Endpoint | Quando usarlo | Consumer del toolbox |
|------|----------|-------------|
| **Connettere gli agenti&#46; Fornisce sempre la** | `{project_endpoint}/toolboxes/{name}/mcp?api-version=v1` | versione predefinita **Sviluppatore del toolbox**. |
| **Testare una versione specifica prima di promuoverla&#46;** | `{project_endpoint}/toolboxes/{name}/versions/{version}/mcp?api-version=v1` | Connetti gli agenti all&#39;endpoint |

> **consumer *Poiché fornisce sempre la versione predefinita, puoi* promuovere nuove versioni.** senza modificare il codice dell&#39;agente né ridistribuirlo
> Connetti l&#39;agente locale **usa**.

### , fornito dal pacchetto

[`toolbox_agent.py`](../../../lesson-6-toolbox/toolbox_agent.py) pre&#45;release `FoundryToolbox`&#46; A differenza di uno strumento MCP ospitato e richiamato dal servizio del modello,
questo adattatore viene eseguito nel processo dell&#39;agente&#46; Autentica `agent-framework-foundry-hosting` sia
l&#39;individuazione degli strumenti sia le chiamate agli strumenti **e mappa le impostazioni di approvazione per singolo strumento del toolbox alle richieste di approvazione di Agent Framework&#46;** Imposta queste variabili nella directory radice del tuo
&#46; Usa l&#39;endpoint HTTPS attendibile del tuo toolbox&#58;

```python
from agent_framework.foundry import FoundryChatClient, FoundryToolbox

# In the sample, `credential` is your AzureCliCredential and `endpoint` is TOOLBOX_ENDPOINT.
toolbox = FoundryToolbox(credential, url=endpoint)
agent = FoundryChatClient(credential=credential).as_agent(name="ToolboxAgent", tools=[toolbox])
```

l&#39;adattatore invia un token bearer di Foundry a quell&#39;URL&#46; `.env`Verifica prima
Usa un client MCP autenticato con l&#39;endpoint

```env
FOUNDRY_PROJECT_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>
TOOLBOX_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>/toolboxes/agent-tools/mcp?api-version=v1
FOUNDRY_MODEL=gpt-5.1
```

> **specifico della versione.** e **per esaminare i nomi degli strumenti&#46; L&#39;elenco conferma l&#39;individuazione, non l&#39;accesso ai servizi downstream&#58; prova una** chiamata a uno strumento in sola lettura prima di promuovere la versione&#46;
> `tools/list` Esegui l&#39;esempio di utilizzo
> Dalla radice del repository&#58;

### Apri l&#39;URL DevUI locale indicato per la porta

Se richiesto, usa il token DevUI mostrato nel

```bash
python lesson-6-toolbox/toolbox_agent.py
```

terminale; è valido solo per questa sessione locale&#46; Per l&#39;esempio precedente, chiedi&#58; «Cerca in Microsoft **8096**. Learn i prerequisiti per un toolbox di Foundry»&#46; Esamina il nome e gli argomenti dello strumento prima di
approvare la ricerca&#46; Se l&#39;individuazione o la chiamata restituisce
oppure
, controlla quale identità accede al toolbox e, separatamente, quale connessione accede al relativo servizio downstream&#46; `401` Per verificare la configurazione dell&#39;esempio `403`senza Azure
esegui

Usa un server MCP loopback e un token sintetico, non un progetto Foundry&#46; **5&#46; Controllo delle versioni&#58; distribuire in sicurezza le modifiche agli strumenti**, Il controllo delle versioni di Toolbox consente di decidere esplicitamente quando le modifiche hanno effetto&#58; `python -m unittest discover -s tests -p test_toolbox_a2a.py`.
Creare

---

## una nuova versione del toolbox con l&#39;insieme aggiornato di strumenti&#46;

Testarla

1. **con l&#39;endpoint** dello sviluppatore
2. **specifico della versione&#46;** Promuoverla (a) quando è tutto pronto&#46;
3. **Ogni agente che punta all&#39;endpoint** consumer `default_version` adotta automaticamente la versione promossa&#58;

nessuna **modifica al codice, nessuna ridistribuzione** La prima versione creata viene promossa automaticamente a quella predefinita&#46; **È l&#39;equivalente, per la governance degli strumenti, di una distribuzione blue
green&#58; convalidi una modifica in isolamento,**. (poi imposti la nuova versione predefinita per tutti i consumer in una volta sola&#46;)

6&#46; Governance&#58; come Toolbox migliora il controllo/Toolbox è
governato per impostazione predefinita

---

## Le leve di governance da conoscere&#58;

RBAC **Assegna il ruolo**. Foundry User

- **nel progetto del toolbox allo.** sviluppatore **che** gestisce le versioni e, per i flussi OAuth, a ogni **utente finale** la cui identità viene usata come proxy&#46;
  Anche gli agenti basati su prompt richiedono l&#39;assegnazione del ruolo alla propria identità di istanza&#46; Per gli agenti ospitati, **verifica i requisiti di autenticazione dell&#39;identità chiamante e della connessione, senza presumere che** le autorizzazioni dello sviluppatore vengano ereditate dal runtime&#46;
  Credenziali centralizzate
  Le credenziali degli strumenti sono conservate nelle
  connessioni
- **di Foundry.** e non nel codice dell&#39;agente **o nei file&#46; La piattaforma le inserisce e rinnova i token in fase di esecuzione&#46;**, Protezioni
  Criterio RAI `.env` Associa un criterio di IA responsabile con nome a una versione del toolbox tramite
- **&#46; Viene eseguito al (livello del toolbox).** indipendentemente da qualsiasi
  `policies.rai_config.rai_policy_name`filtro dei contenuti a livello di modello e analizza gli input e gli output degli strumenti&#46; **L&#39;approvazione MCP**, riporta il criterio per singolo strumento&#46; L&#39;endpoint del toolbox
  non
- **blocca.** `tools/list` le chiamate per **&#58; il**
  runtime dell&#39;agente `tools/call` deve fermarsi e attendere `require_approval="always"`la decisione dell&#39;utente prima di ogni chiamata&#46; Non sostituire i metadati dei criteri dell&#39;adattatore con un&#39;impostazione generica «non richiedere mai»&#46; Consulta **Applicare l&#39;approvazione degli strumenti** Rete privata
  Toolbox supporta configurazioni di rete virtuale per le aziende che
  mantengono il traffico all&#39;interno della propria rete&#46; [Visibilità](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/use-toolbox-hosted-agent#enforce-tool-approval).
- **Poiché gli strumenti sono catalogati centralmente, finalmente puoi avere un inventario di ciò che.** esiste e di chi lo usa&#46;
  Esercizi pratici
- **Rifattorizzare la lezione 4.** L&#39;agente della lezione 4 codifica direttamente lo strumento MCP di Microsoft Learn&#46; Descrivi come
  sposteresti lo strumento in un

---

## toolbox e reindirizzeresti

1. **all&#39;endpoint consumer del toolbox&#46; Cosa cambia in.** ? Cosa non vi risiede più?
   Progettare l&#39;aumento di una versione `agent-tools` Devi aggiungere uno strumento Web Search a un toolbox attivo usato da cinque `main.py` agenti&#46; Descrivi la sequenza crea → testa → promuovi e spiega perché nessuno dei cinque agenti
   deve essere ridistribuito&#46; `main.py`Scegliere le identità di autenticazione
2. **Per un agente ospitato che chiama uno strumento MCP basato su OAuth tramite un.** toolbox, elenca quali identità richiedono il ruolo
   Foundry User
   e perché&#46;
3. **Posizionamento delle protezioni.** Spiega la differenza tra un filtro dei contenuti a livello di modello e una
   protezione del toolbox e descrivi uno scenario in cui è necessaria proprio la protezione del toolbox&#46; **Correlato&#58; skill** Un toolbox condivide
4. **strumenti.** elementi che un agente può chiamare
   &#46; Una

---

## skill

condivide **istruzioni** (un pacchetto di conoscenze versionato che l&#39;agente segue)La **lezione 14** anteprima **confronta i due e mostra come creare e versionare una skill&#46;** (Risorse). [Creare, testare e distribuire un toolbox in Foundry](../lesson-14-memory-and-skills/README.md) (Catalogo degli strumenti — Foundry Agent Service) Microsoft Agent Framework — provider Microsoft Foundry

---

## strumenti

- [Panoramica delle protezioni](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/toolbox)
- [Iniziare a usare Foundry in VS Code](https://learn.microsoft.com/azure/foundry/agents/concepts/tool-catalog)
- [Foundry Toolkit (Model Context Protocol)](https://learn.microsoft.com/agent-framework/agents/providers/microsoft-foundry)
- [Panoramica di Foundry Agent Service](https://learn.microsoft.com/azure/foundry/guardrails/guardrails-overview)
- [Agenti basati su prompt in Foundry Agent Service (Usare l&#39;harness Microsoft Copilot con agenti basati su prompt)](https://learn.microsoft.com/azure/ai-foundry/how-to/develop/get-started-projects-vs-code)
- [anteprima](https://modelcontextprotocol.io/)
- [Annuncio dell&#39;harness Microsoft Copilot e resilienza degli agenti ospitati](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Agenti basati sull&#39;harness Microsoft Copilot in Copilot Studio](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Uso dell&#39;harness Microsoft Copilot con agenti basati su prompt (anteprima)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Annuncio dell&#39;harness Microsoft Copilot e resilienza degli agenti ospitati](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agenti basati sull&#39;harness Microsoft Copilot in Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Confronta gli agenti dichiarativi e gli agenti con motore personalizzato per Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integrazione di Microsoft Agent Framework con Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)

---

**Precedente:** [Lezione 5 — Agenti ospitati in produzione](../lesson-5-hosted-agents-production/README.md)
&nbsp;·&nbsp; **Successivo:** [Lezione 7 — Multi-agente e A2A](../lesson-7-multi-agent-a2a/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Disclaimer**:
Questo documento è stato tradotto utilizzando il servizio di traduzione AI [Co-op Translator](https://github.com/Azure/co-op-translator). Sebbene ci impegniamo per garantire la precisione, si prega di notare che le traduzioni automatizzate possono contenere errori o imprecisioni. Il documento originale nella sua lingua nativa deve essere considerato la fonte autorevole. Per informazioni critiche, si raccomanda una traduzione professionale effettuata da un essere umano. Non siamo responsabili per eventuali malintesi o interpretazioni errate derivanti dall’uso di questa traduzione.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->