# Lezione 6: Microsoft Toolbox — strumenti governati per gli agenti

Di [Lezione 5](../lesson-5-hosted-agents-production/README.md) il tuo agente ospitato viene eseguito in
produzione con l'archiviazione e il livello di governance di cui ha bisogno la tua organizzazione. Ma ripensa all'
agente della Lezione 4: ogni strumento era **codificato direttamente** in `main.py` — l'URL MCP di Microsoft Learn, l'archivio vettoriale per la ricerca nei file e così via. Funziona per un solo agente. Ma
la ricerca nei file e così via. Funziona per un solo agente. Ma non **non** si adatta a
un'organizzazione con decine di agenti e team.

Questa lezione presenta **Microsoft Toolbox**: il modo in cui Foundry consente di definire un insieme curato di
strumenti **una volta**, gestirli **centralmente**, ed esporli a qualsiasi agente tramite un **unico
endpoint governato**. Il [servizio Toolbox è disponibile a livello generale](https://devblogs.microsoft.com/foundry/whats-new-in-microsoft-foundry-july-august-2026/);
i singoli strumenti e le integrazioni client possono avere uno stato di rilascio diverso.

## Obiettivi di apprendimento

Al termine di questa lezione sarai in grado di:

- Spiegare il problema della proliferazione degli strumenti che Toolbox risolve.
- Descrivere come creare, individuare, usare e governare gli strumenti di Toolbox.
- **Creare** una versione di Toolbox con Foundry SDK.
- **Usare** un Toolbox da un agente locale di Microsoft Agent Framework tramite un unico endpoint MCP.
- Usare **il versionamento** per distribuire modifiche agli strumenti senza modificare il codice dell'agente né ridistribuirlo.
- Applicare **la governance**: RBAC, inserimento delle credenziali e criteri di protezione (RAI) .

---

## Prerequisiti

1. Aver completato [la Lezione 4](../lesson-4-agentdeployment/README.md) e, preferibilmente,
   [la Lezione 5](../lesson-5-hosted-agents-production/README.md).
2. Un **progetto Microsoft Foundry** con autorizzazioni per creare e gestire risorse Toolbox.
3. **Azure CLI** autenticata: `az login`. L'esempio richiede token per
   `https://ai.azure.com/.default` usando la tua identità di sviluppatore.
4. **Python 3.12+** con le dipendenze del corso installate (`python -m pip install -r requirements.txt`
   dalla radice del repository).
5. Una distribuzione del modello (ad esempio `gpt-5.1`). Nella radice `.env`, imposta `FOUNDRY_PROJECT_ENDPOINT`
   sull'endpoint del progetto e `FOUNDRY_MODEL` sul **nome della distribuzione**.

---

## 1. Il problema: la proliferazione degli strumenti

Un singolo agente può dipendere da molti strumenti — API REST, server MCP, connettori e flussi — ciascuno
con un proprio modello di autenticazione e un team responsabile. Quando si estende l'uso a un'organizzazione:

- I team **reimplementano gli stessi strumenti** in modo indipendente.
- **Le credenziali vengono duplicate** tra agenti e repository.
- **La governance diventa incoerente** — ogni agente applica (o dimentica) le regole per conto proprio.
- C'è **poca visibilità** sugli strumenti esistenti e su chi li usa.

Gli sviluppatori restano bloccati — non perché i modelli non siano capaci, ma perché **l'integrazione degli strumenti diventa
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

Le aziende dispongono già dell'infrastruttura: gateway, depositi di credenziali, criteri e osservabilità.
Mancava un'esperienza per gli sviluppatori che riunisse tutto in qualcosa di **riutilizzabile,
individuabile e governato per impostazione predefinita**. Questo è Toolbox.

---

## 2. Che cos'è un Toolbox

Un **Toolbox** è una **risorsa Foundry gestita**. Definisci una volta un insieme curato di strumenti e li gestisci
centralmente in Foundry, esponendoli tramite **un unico endpoint compatibile con MCP** che qualsiasi
agente può usare. In fase di esecuzione, la piattaforma gestisce **l'inserimento delle credenziali, il rinnovo dei token e
l'applicazione dei criteri aziendali**.

Poiché un Toolbox è una risorsa gestita, puoi aggiungere, rimuovere o riconfigurare gli strumenti **senza
modificare il codice dell'agente** — l'agente si connette sempre allo stesso endpoint.

La [panoramica di Toolbox](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/toolbox-overview)
descrive quattro modi di lavorare con gli strumenti:

| Pilastro | Funzionalità |
|--------|-----------------|
| **Creazione** | Selezionare gli strumenti, configurarne le connessioni e pubblicare una versione. |
| **Individuazione** | Usare la ricerca degli strumenti per trovare quelli pertinenti senza elencare ogni definizione in ciascuna richiesta al modello. |
| **Uso** | Connettere un agente a un unico endpoint compatibile con MCP per individuare e chiamare gli strumenti. |
| **Governance** | Gestire centralmente accesso, criteri e promozione delle versioni. |

La superficie di utilizzo è **aperta**: qualsiasi runtime o client compatibile con MCP può usare un Toolbox:
Microsoft Agent Framework, LangGraph, GitHub Copilot, Claude Code, Microsoft Copilot Studio o
codice personalizzato.

I Toolbox sono condivisibili tra diversi tipi di agenti e non sono riservati agli agenti ospitati.
Un agente basato su prompt che usa l'harness di Microsoft Copilot **(anteprima)** può chiamare un Toolbox, ma la propria
identità dell'istanza richiede il ruolo **Foundry User** nel progetto, separatamente dal ruolo assegnato al tuo utente.
Assegna quel ruolo solo dopo aver creato l'agente; consulta i
[prerequisiti per l'identità dell'harness](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness#prerequisites).

### Tipi di strumenti che un Toolbox può contenere

Ricerca sul Web · MCP · Azure AI Search · Interprete di codice · Ricerca nei file · OpenAPI · **da agente ad agente
(A2A)** · Fabric IQ · Ricerca strumenti · Work IQ · Automazione browser · Riferimenti a competenze (anteprima), oltre a un
**criterio di protezione (RAI) di** applicato a livello di Toolbox.

> **Suggerimento:** Usa nomi distinti e descrizioni chiare, in modo che il modello possa distinguere strumenti simili.
> Consulta la [guida di Toolbox](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/toolbox)
> per verificare il supporto per strumento, area geografica, modello e client.

---

## 3. Creare un Toolbox

Con il pacchetto `azure-ai-projects` del corso, usa `project.toolboxes.create_version` e una classe di strumenti specifica per Toolbox. L'esempio seguente pubblica una versione contenente la ricerca in sola lettura nella documentazione di
Microsoft Learn.
L'esecuzione scrive nel tuo progetto Foundry. **Se hai già**. un Toolbox, salta questo passaggio e usa il relativo endpoint per i consumer.
Il server MCP pubblico di Learn non richiede credenziali downstream. Per un server protetto,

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

configura una connessione Foundry
e fai riferimento alla sua **connessione** ; non inserire una chiave API `project_connection_id`nel tuo agente. Puoi anche gestire i Toolbox con l'API REST,
con l'API REST `azd`oppure con Foundry Toolkit.

---

## 4. Usare un Toolbox dal tuo agente

Un Toolbox espone un **endpoint MCP**. Esistono due modalità:

| Ruolo | Endpoint | Quando usarlo |
|------|----------|-------------|
| **Consumer del Toolbox** | `{project_endpoint}/toolboxes/{name}/mcp?api-version=v1` | Connettere gli agenti. Fornisce sempre la **versione predefinita**. |
| **Sviluppatore del Toolbox** | `{project_endpoint}/toolboxes/{name}/versions/{version}/mcp?api-version=v1` | Provare una versione specifica prima di promuoverla. |

> **Connetti gli agenti all'endpoint *consumer* Poiché fornisce sempre la versione predefinita, puoi.** promuovere nuove versioni
> senza modificare il codice dell'agente né ridistribuirlo **Collega l'agente locale**.

### usa

[`toolbox_agent.py`](../../../lesson-6-toolbox/toolbox_agent.py) , fornito dal pacchetto `FoundryToolbox`in prerelease
. A differenza di uno strumento MCP ospitato e invocato dal servizio del modello, `agent-framework-foundry-hosting` questo adattatore viene eseguito nel processo dell'agente. Autentica
sia **l'individuazione degli strumenti che le relative chiamate** e mappa le impostazioni di approvazione per ogni strumento del Toolbox alle richieste di approvazione di Agent Framework.
Imposta queste variabili nella radice del tuo

```python
from agent_framework.foundry import FoundryChatClient, FoundryToolbox

# In the sample, `credential` is your AzureCliCredential and `endpoint` is TOOLBOX_ENDPOINT.
toolbox = FoundryToolbox(credential, url=endpoint)
agent = FoundryChatClient(credential=credential).as_agent(name="ToolboxAgent", tools=[toolbox])
```

. Usa l'endpoint HTTPS attendibile del tuo Toolbox: `.env`l'adattatore invia un token bearer di Foundry a quell'URL.
Verifica prima

```env
FOUNDRY_PROJECT_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>
TOOLBOX_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>/toolboxes/agent-tools/mcp?api-version=v1
FOUNDRY_MODEL=gpt-5.1
```

> **Usa un client MCP autenticato con l'endpoint.** specifico della versione **e** per esaminare i nomi degli strumenti. L'elenco conferma che gli strumenti sono individuabili, non che vi sia accesso ai servizi downstream: prova una
> `tools/list` chiamata a uno strumento in sola lettura prima di promuovere la versione.
> Esegui l'esempio di utilizzo

### Dalla radice del repository:

Apri l'URL DevUI locale indicato per la porta

```bash
python lesson-6-toolbox/toolbox_agent.py
```

Se richiesto, usa il token DevUI mostrato nel **8096**. terminale; è valido solo per questa sessione locale. Per l'esempio precedente, chiedi: «Cerca in Microsoft
Learn i prerequisiti per un Toolbox di Foundry». Esamina il nome e gli argomenti dello strumento prima di
approvare la ricerca. Se l'individuazione o la chiamata restituisce
oppure `401` , controlla quale identità `403`accede al Toolbox e, separatamente, quale connessione accede al servizio downstream.
Per verificare la configurazione dell'esempio

senza Azure **esegui**, Usa un server MCP in loopback e un token sintetico, non un progetto Foundry. `python -m unittest discover -s tests -p test_toolbox_a2a.py`.
5. Versionamento: distribuire le modifiche agli strumenti in sicurezza

---

## Il versionamento di Toolbox ti offre un controllo esplicito su quando entrano in vigore le modifiche:

Crea

1. **una nuova versione di Toolbox con l'insieme di strumenti aggiornato.** Provala
2. **tramite l'endpoint** di sviluppo (specifico della versione.) Promuovila
3. **a** quando sei pronto. `default_version` Ogni agente connesso all'endpoint

consumer **adotta automaticamente la versione promossa:** nessuna **modifica del codice e nessuna ridistribuzione
La prima versione creata viene promossa automaticamente a quella predefinita.**. (Questo è l'equivalente, per la governance degli strumenti, di una distribuzione blue)

green: convalidi una modifica in isolamento,/poi imposti la versione predefinita per tutti i consumer in una volta sola.
6. Governance: come Toolbox migliora il controllo

---

## Toolbox è

governato per impostazione predefinita **Questi sono gli strumenti di governance da conoscere:**. RBAC

- **Assegna il ruolo.** Foundry User **nel progetto del Toolbox allo** sviluppatore **che** gestisce le versioni e, per i flussi OAuth, a ciascun
  utente finale **la cui identità viene usata come proxy.** Anche gli agenti basati su prompt necessitano dell'assegnazione sulla propria identità di istanza. Per gli agenti ospitati,
  verifica i requisiti di autenticazione dell'identità chiamante e della connessione invece di dare per scontato
  che le autorizzazioni di sviluppo siano disponibili anche nel runtime.
  Credenziali centralizzate
- **Le credenziali degli strumenti si trovano nelle.** connessioni **di Foundry,**, non nel codice dell'agente
  o nei `.env` file. La piattaforma le inserisce e rinnova i token in fase di esecuzione.
- **Criteri di protezione (criterio RAI).** Associa a una versione di Toolbox un criterio di IA responsabile con nome tramite
  `policies.rai_config.rai_policy_name`. Viene eseguito a livello di **Toolbox**, indipendentemente da qualsiasi
  filtro dei contenuti a livello di modello, esaminando gli input e gli output degli strumenti.
- **L'approvazione MCP.** `tools/list` riporta il criterio per ogni strumento. L'endpoint Toolbox **non**
  blocca `tools/call` le chiamate `require_approval="always"`: il **runtime dell'agente** deve fermarsi e attendere
  la decisione dell'utente prima di ogni chiamata. Non sovrascrivere i metadati dei criteri dell'adattatore impostando un generico «non richiedere mai». Consulta
  Applica l'approvazione degli strumenti [Rete privata](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/use-toolbox-hosted-agent#enforce-tool-approval).
- **Toolbox supporta configurazioni di rete virtuale per le aziende che.** vogliono mantenere il traffico all'interno della propria rete.
  Visibilità
- **Poiché gli strumenti sono catalogati centralmente, puoi finalmente sapere che cosa.** esiste e chi lo utilizza.
  Esercizi pratici

---

## Rifattorizzare la Lezione 4

1. **L'agente della Lezione 4 codifica direttamente lo strumento MCP di Microsoft Learn. Abbozza come.** sposteresti lo strumento in un
   Toolbox e reindirizzeresti `agent-tools` verso il consumer del Toolbox `main.py` endpoint. Che cosa cambia in
   ? Che cosa non vi si trova più? `main.py`Progettare un aggiornamento di versione
2. **Devi aggiungere uno strumento di ricerca sul Web a un Toolbox attivo usato da cinque.** agenti. Descrivi la sequenza crea → prova → promuovi e spiega perché nessuno dei cinque agenti
   deve essere ridistribuito.
   Scegliere le identità di autenticazione
3. **Per un agente ospitato che chiama, tramite un.** Toolbox, uno strumento MCP basato su OAuth, indica quali identità devono avere il ruolo
   Foundry User **e perché.** Posizionamento dei criteri di protezione
4. **Spiega la differenza tra un filtro dei contenuti a livello di modello e un.** criterio di protezione di Toolbox e indica uno scenario in cui è necessario specificamente il criterio di protezione di Toolbox.
   Correlato: competenze

---

## Un Toolbox condivide

strumenti **elementi che un agente può chiamare** (. Una)competenza **condivide** istruzioni **un pacchetto versionato di conoscenze che un agente segue** (La). [Lezione 14](../lesson-14-memory-and-skills/README.md) (anteprima) confronta i due elementi e mostra come creare e versionare una competenza.

---

## Risorse

- [Creare, testare e distribuire un Toolbox in Foundry](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/toolbox)
- [Catalogo degli strumenti — Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/tool-catalog)
- [Microsoft Agent Framework — provider Microsoft Foundry (strumenti)](https://learn.microsoft.com/agent-framework/agents/providers/microsoft-foundry)
- [Panoramica dei criteri di protezione](https://learn.microsoft.com/azure/foundry/guardrails/guardrails-overview)
- [Iniziare a usare Foundry in VS Code (Foundry Toolkit)](https://learn.microsoft.com/azure/ai-foundry/how-to/develop/get-started-projects-vs-code)
- [Model Context Protocol](https://modelcontextprotocol.io/)
- [Panoramica di Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Agenti basati su prompt in Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Usare l'harness di Microsoft Copilot con gli agenti basati su prompt (anteprima)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Annuncio dell'harness di Microsoft Copilot e resilienza degli agenti ospitati](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agenti basati sull'harness di Microsoft Copilot in Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Confronta gli agenti basati su motori dichiarativi e personalizzati per Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integrazione di Microsoft Agent Framework con Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)

---

**Precedente:** [Lezione 5 — Agenti ospitati in produzione](../lesson-5-hosted-agents-production/README.md)
&nbsp;·&nbsp; **Successiva:** [Lezione 7 — Multi-agente e A2A](../lesson-7-multi-agent-a2a/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Disclaimer**:
Questo documento è stato tradotto utilizzando il servizio di traduzione AI [Co-op Translator](https://github.com/Azure/co-op-translator). Sebbene ci impegniamo per garantire la precisione, si prega di notare che le traduzioni automatizzate possono contenere errori o imprecisioni. Il documento originale nella sua lingua nativa deve essere considerato la fonte autorevole. Per informazioni critiche, si raccomanda una traduzione professionale effettuata da un essere umano. Non siamo responsabili per eventuali malintesi o interpretazioni errate derivanti dall’uso di questa traduzione.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->