# Lezione 8: Agenti ospitati nel proprio cluster AKS (Anteprima)

In [Lezione 4](../lesson-4-agentdeployment/README.md) hai distribuito un agente ospitato e Microsoft
Foundry lo ha eseguito per te. In [Lezione 5](../lesson-5-hosted-agents-production/README.md) hai
imparato a governarlo. Per molti team, fermarsi qui è la scelta giusta.

Alcune organizzazioni hanno un requisito in più: **i carichi di lavoro degli agenti devono essere eseguiti entro il
perimetro Kubernetes che già gestiscono**, con la propria rete, i propri criteri, il proprio monitoraggio e la propria
pianificazione della capacità. La funzionalità Foundry **agente ospitato nel proprio cluster AKS** detta anche
**bring your own AKS (BYO AKS)**, è pensata per questo scenario. L'agente viene eseguito in un cluster
Azure Kubernetes Service (AKS) di tua proprietà e **Foundry Agent Service resta il servizio in cui
lo distribuisci, ne gestisci le versioni e lo richiami**.

> **Anteprima.** La funzionalità per ospitare un agente nel proprio cluster AKS è in **anteprima pubblica**. Si applicano le
> [Condizioni d'uso supplementari per le anteprime di Microsoft Azure](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> ; le funzionalità possono cambiare e l'esempio di Microsoft è descritto come *non* un
> modello pronto per la produzione. Inoltre, richiede una sottoscrizione e un'area abilitate per l'anteprima. I nodi AKS, la distribuzione del modello, il registro dei container, l'archiviazione e i dati di telemetria comportano tutti
> costi di Azure
> **costi di Azure**.

> **Cosa è stato convalidato in questo repository.** Lo strumento di verifica preliminare, l'agente di esempio, il
> manifest e i test di questa lezione sono coperti da controlli CI offline che non richiedono un account Azure.
> L'immagine del container è stata compilata localmente: `/readiness` ha restituito HTTP 200 e il controllo di integrità di Docker
> è stato superato. Il flusso di lavoro ospitato su GitHub non è ancora stato eseguito. I passaggi di
> provisioning, distribuzione e verifica del cluster seguono Microsoft Learn e l'
> esempio ufficiale, ma questo corso non li ha **eseguiti da inizio a fine**: richiedono una
> sottoscrizione abilitata per l'anteprima e nodi AKS a pagamento. In particolare, la `gpt-5.1` distribuzione con
> `FoundryChatClient` è la scelta di questo corso; l'esempio ufficiale usa `gpt-oss-120b`. Prima di pianificare l'uso di una funzionalità, consulta l'articolo sulla
> [disponibilità della funzionalità](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
> per verificarne lo stato attuale.

## Obiettivi di apprendimento

Al termine di questa lezione sarai in grado di:

- Decidere quando ospitare un agente nel **proprio cluster AKS** anziché nell'infrastruttura di hosting gestita da Foundry.
- Spiegare **chi gestisce cosa** (tra Foundry, te e Azure) e quali **identità** sono coinvolte.
- Elencare le **limitazioni dell'anteprima** che influiscono sulla progettazione prima di iniziare a creare.
- **Verificare un cluster AKS** rispetto ai requisiti documentati con uno strumento di verifica preliminare eseguibile.
- Leggere un `azure.yaml` che collega un progetto Foundry a un cluster e distribuisce un **container**
  con un agente ospitato.
- Distribuire, richiamare e monitorare l'agente, sapendo quali componenti devi monitorare autonomamente.

---

## Prerequisiti

1. Hai completato [Lezione 4](../lesson-4-agentdeployment/README.md) (e sai cos'è un agente ospitato)
   e hai letto [Lezione 5](../lesson-5-hosted-agents-production/README.md).
2. Una sottoscrizione e un'area di Azure **abilitate per l'anteprima BYO AKS**. Per consentire a Foundry di creare
   le identità di supporto e le assegnazioni di ruolo, il tuo account deve disporre del ruolo **Proprietario**, o
   **Collaboratore** più il ruolo **Amministratore del controllo degli accessi in base al ruolo**, sulla sottoscrizione.
   Un amministratore può effettuare prima il provisioning di queste risorse; vedi
   [preparazione manuale delle risorse](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources).
3. Quota per una distribuzione `gpt-5.1` Global Standard e per il pool di nodi dell'agente AKS.
4. Strumenti locali: Azure CLI, **Azure Developer CLI (`azd`) 1.27.1 o versione successiva**, Python 3.13,
   `kubectl` e Azure `kubelogin`.
5. Le estensioni usate dall'anteprima:

   ```bash
   az extension add --name aks-preview --upgrade
   az extension add --name application-insights --upgrade
   azd extension install microsoft.foundry --source azd
   ```

Per le parti offline di questa lezione (lo strumento di verifica preliminare e i test) ti servono solo le
dipendenze del corso dalla radice del repository (`python -m pip install -r requirements.txt`).

---

## 1. Perché ospitare gli agenti nel proprio cluster AKS?

Consideralo come una scelta relativa a **dove risiede la capacità di calcolo**. Il codice dell'agente, il protocollo Responses e
il modo in cui richiami l'agente restano invariati. Cambia solo chi è proprietario delle macchine sottostanti.

| Scegli... | Quando |
|---|---|
| **Hosting gestito da Foundry** (Lezioni 4 e 5) | Vuoi ridurre al minimo il lavoro operativo. Microsoft gestisce l'infrastruttura di hosting. È l'opzione predefinita e offre il maggior numero di funzionalità. |
| **Il tuo cluster AKS** (questa lezione) | I criteri richiedono che i carichi di lavoro vengano eseguiti nel tuo perimetro Kubernetes; hai già pratiche di governance, rete, monitoraggio e gestione della capacità per AKS; oppure hai bisogno di una rete, identità, archiviazione e registro gestiti dal cliente per le risorse di calcolo dell'agente. |

La responsabilità è **condivisa**:

| Gestito da Microsoft | Gestito da te |
|---|---|
| Foundry Agent Service e le relative API | Il cluster AKS, i pool di nodi, le versioni di Kubernetes e le immagini dei nodi |
| La distribuzione e l'aggiornamento dei componenti Foundry installati nel tuo cluster | Reti virtuali, DNS, route, firewall ed endpoint privati |
| Orchestrazione dell'agente e instradamento autenticato delle chiamate | Identità gestite, assegnazioni di ruolo, archiviazione e Azure Container Registry |
| Integrità del servizio Foundry | Codice dell'agente, immagini dei container, capacità del cluster e monitoraggio personalizzato |

> **Punto chiave:** BYO AKS trasferisce **la gestione operativa** a te. Se nessuno del tuo team vuole applicare patch alle immagini dei nodi e dimensionare i pool di nodi, continua a usare l'hosting gestito da Foundry.
> immagini e dimensionare i pool di nodi, continua a usare l'hosting gestito da Foundry.

---

## 2. Come funziona

Foundry resta il **punto di accesso al servizio**. L'agente viene eseguito come carico di lavoro Kubernetes in un
pool di nodi dedicato e isolato nel tuo cluster. I componenti installati da Foundry (un'estensione AKS)
traducono le distribuzioni degli agenti in risorse Kubernetes e vi instradano le richieste.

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

Cinque identità mantengono separate le responsabilità. Sapere quale sia quale può farti risparmiare ore di
debug:

| Identità | Scopo |
|---|---|
| **Tu (l'operatore)** | Crei la configurazione di hosting e distribuisci gli agenti. Non viene usata dall'agente in esecuzione. |
| **Identità gestita di hosting** | Foundry la usa per installare e gestire i componenti Foundry nel tuo cluster. |
| **Identità gestita del carico di lavoro** | Usata dai carichi di lavoro degli agenti per accedere all'archiviazione degli snapshot delle sessioni. |
| **Identità kubelet di AKS** | Autentica il nodo quando scarica l'immagine dell'agente da Azure Container Registry. Il container dell'agente non scarica la propria immagine. |
| **Identità dell'istanza dell'agente** | L'identità dell'agente distribuito. Deve avere accesso al tuo **modello**. |

Le sessioni degli agenti vengono sospese e riprese archiviando la directory home di ciascuna sessione in un
account di archiviazione **di tua proprietà**. Microsoft ne gestisce i contenuti, che possono essere modificati o eliminati
senza preavviso. Considerala uno stato della piattaforma, non un luogo in cui conservare i tuoi dati.

Leggi l'articolo completo sull' [architettura](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
per informazioni sui flussi di rete, TLS interno e gestione dei certificati.

---

## 3. Verifica le limitazioni prima di iniziare

Molte funzionalità degli agenti ospitati funzionano allo stesso modo con entrambe le opzioni di hosting, ma non tutte. Pianifica
tenendo conto di queste differenze (situazione aggiornata all'anteprima di dicembre 2026; verifica sempre di nuovo l'
[articolo sulla disponibilità della funzionalità](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)).

**Non supportato nell'anteprima:**

- **Distribuzione dal codice sorgente.** Il `azure.yaml` di Lezione 4 `codeConfiguration`usa
  In AKS devi **fornire un'immagine del container** al suo posto; per questo questa lezione ha un
  [`Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile).
- Pubblicazione diretta in Microsoft 365 Copilot e Teams.
- Comandi di calcolo della sessione e porte di sessione esposte.
- Governance con Azure Policy per l'uscita di rete, snapshot della memoria all'avvio e catalogo delle competenze private.
- Il **runtime Microsoft Copilot**. È un runtime per agenti basati su prompt (vedi
  [Lezione 5](../lesson-5-hosted-agents-production/README.md#2-hosted-agent-prompt-agent-or-copilot-harness)),
  quindi non si applica in questo caso.

**Disponibile, con differenze:**

- Le sessioni simultanee dipendono dalla **capacità del tuo pool di nodi**, e non da un limite fisso della piattaforma.
- I criteri per il traffico in uscita dalla rete sono disponibili, tranne che per le intestazioni basate su segreti.
- Terraform è supportato come **Terraform autonomo** ma non tramite `azd`.
- I registri di terze parti (JFrog, Harbor) funzionano tramite un provider di credenziali Kubernetes che
  installi sui nodi.

**Problema noto:** in Giappone occidentale, Polonia centrale, Svizzera occidentale, Regno Unito occidentale e Stati Uniti centrali occidentali,
il traffico da Foundry al tuo cluster usa la **rete** pubblica, anche con una rete virtuale
personalizzata.

---

## 4. Passaggio 1: verifica il cluster

Un cluster quasi conforme può fallire tardi e lentamente. L'anteprima richiede impostazioni specifiche, quindi
verificale prima. Questa lezione include [`aks_preflight.py`](../../../lesson-8-hosted-agents-on-aks/aks_preflight.py)un piccolo strumento che
legge l'output di `az aks show` e segnala ogni requisito documentato come **SUPERATO**, **NON SUPERATO**
o **AVVISO**.

| Area | Requisito |
|---|---|
| Cluster | AKS **Standard** (non Automatic), Kubernetes **1.31 o versione successiva**, identità gestita (non un'entità servizio) |
| Rete | **Azure CNI Overlay** oppure **Azure CNI Pod Subnet**, con criteri di rete **abilitati** kubenet e Azure CNI Node Subnet non sono supportati (kubenet e Azure CNI Node Subnet non sono supportati) |
| Identità | **emittente OIDC** e **Workload Identity** abilitati |
| Pool di agenti | Un pool **User** dedicato su **Azure Linux** con **`KataVmIsolation`**, almeno un nodo, immagine del nodo `AKSAzureLinux-V3katagen2-202608.14.0` o successiva e l'etichetta `agents.ai.azure.com/sandbox-node=true` |
| Stato | Il cluster **e** il pool di agenti riportano entrambi `Succeeded` |
| Area | Il cluster si trova nella **stessa area** dell'account Foundry e nella stessa sottoscrizione |

Eseguilo sul tuo cluster (in sola lettura, effettua solo chiamate `az aks show`):

```bash
python lesson-8-hosted-agents-on-aks/aks_preflight.py \
  --resource-group <aks-resource-group> --name <aks-name> --foundry-location <region>
```

Oppure eseguilo su un output salvato, senza alcun accesso ad Azure:

```bash
az aks show --resource-group <aks-resource-group> --name <aks-name> --output json > cluster.json
python lesson-8-hosted-agents-on-aks/aks_preflight.py --cluster-json cluster.json
```

Ecco come appare un cluster con alcuni errori (si tratta di un esempio sintetico):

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

Il codice di uscita è `0` se non ci sono errori, `1` se un requisito non è soddisfatto e `2` se non è possibile leggere il cluster
; puoi quindi usarlo in una pipeline. Non stampa mai gli ID della sottoscrizione o delle risorse.

> **Un risultato positivo è necessario, ma non sufficiente.** Lo strumento non verifica la rete né le
> regole del firewall, le autorizzazioni, la quota o l'abilitazione dell'anteprima.

Non hai un cluster compatibile? Il repository ufficiale degli esempi
[`Azure-Samples/foundry-hosted-agents-on-your-aks`](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks),
include uno `provision_aks` script che ne crea uno (Azure CNI Overlay, OIDC, Workload Identity
e un pool sandbox Kata). Eseguilo una volta senza `-Apply` per esaminare prima il piano, quindi esegui
la verifica preliminare sul risultato.

---

## 5. Passaggio 2: pianifica rete e autorizzazioni

Foundry deve poter raggiungere il tuo cluster e i tuoi agenti devono poter raggiungere le rispettive dipendenze. Esamina le
[regole di rete e del firewall](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
**prima** del provisioning. Gli aspetti più spesso determinanti sono:

- **Traffico in ingresso.** Foundry raggiunge il `foundry-router` servizio nel cluster. Con la rete
  privata, consenti il traffico TCP 443 dalla subnet delegata di Foundry (una `/27` subnet di dimensioni pari o superiori
  delegata a `Microsoft.App/environments`) verso il suo bilanciatore del carico interno. Se il tuo account Foundry
  non usa l'iniezione in una rete virtuale privata (e nelle aree interessate dal problema noto elencate di seguito,),
  Foundry usa un bilanciatore del carico **pubblico** ; consenti il traffico TCP 443 verso il relativo IP dal
  `AzureMachineLearning` tag di servizio (`AzureCloud` negli Stati Uniti orientali 2 e nell'Europa settentrionale centrale)e non
  interporre un proxy o un firewall per applicazioni Web che termini TLS.
- **Traffico in uscita.** Consenti l'accesso all'estensione AKS, a Microsoft Container Registry, a Microsoft Entra ID,
  al tuo registro, all'archiviazione degli snapshot delle sessioni, ai dati di telemetria e agli endpoint Foundry. Non applicare
  l'ispezione TLS al piano di controllo AKS, a Microsoft Container Registry o all'accesso a Entra.
- **Il blocco di questi endpoint può causare timeout del provisioning o degli aggiornamenti dell'estensione**, quindi un
  blocco `azd provision` è spesso dovuto a un problema del firewall.

---

## 6. Passaggio 3: esamina l'agente e il manifest

L'esempio è volutamente essenziale, in modo che **l'hosting** sia l'argomento della lezione, non l'agente.

**[`agent/main.py`](../../../lesson-8-hosted-agents-on-aks/agent/main.py)** è un normale agente Microsoft Agent Framework, servito da
`ResponsesHostServer`, proprio come in Lezione 4. L'unica aggiunta è uno strumento,
`describe_runtime`, che restituisce informazioni sul processo che risponde (nome host, versione di Python
e presenza delle variabili di servizio Kubernetes). Le istruzioni indicano al modello di riferire
solo ciò che restituisce lo strumento, così l'agente non *afferma* di essere in esecuzione su AKS senza prove.

**[`agent/Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile)** compila l'immagine. L'immagine di un agente ospitato deve essere in ascolto
sulla porta **8088** e rispondere `/readiness`, come quella della Lezione 4.

**[`azure.yaml`](../../../lesson-8-hosted-agents-on-aks/azure.yaml)** è il punto in cui entra in gioco BYO AKS. Contano tre parti:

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

- `agentHosting.clusterResourceId` indica `azd` a quale cluster collegare il progetto Foundry.
  Senza di essa, `azd` non crea tale connessione. (Se crei la risorsa Foundry nel
  portale di Azure e scegli **Cluster AKS connesso**, il portale crea la connessione e puoi
  rimuovere questo blocco.)
- `docker` con `remoteBuild: true` distribuisce un **contenitore**. Non esiste `codeConfiguration`,
  perché la distribuzione del codice sorgente non è supportata su AKS.
- La distribuzione del modello è `gpt-5.1`lo standard del corso. L'esempio ufficiale Microsoft usa
  `gpt-oss-120b` e cambia le librerie client per usarlo; questo esempio mantiene lo stesso
  `FoundryChatClient` del resto del corso.

> **Nota.** L'account Foundry e il cluster AKS devono trovarsi nella **stessa area** e nella stessa
> sottoscrizione. Imposta `AZURE_LOCATION` sull'area del cluster.

---

## 7. Passaggio 4: provisioning e distribuzione

Esegui questi comandi da `lesson-8-hosted-agents-on-aks`. Creano risorse a pagamento. Sostituisci i
segnaposto con i tuoi valori e **non inserirli mai nei commit**; `azd` memorizza i valori dell'ambiente in una
cartella esclusa da git `.azure/` .

**1. Abilita la funzionalità di anteprima nella shell in cui esegui `azd provision`:**

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_BYO_AKS = "true"
```

```bash
export AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true
```

**2. Crea un ambiente e collegalo al cluster:**

```bash
azd env new <environment-name> --subscription "<subscription-id>" --location "<aks-region>"
azd env set AKS_RESOURCE_ID "<aks-resource-id>"
azd env set AZURE_RESOURCE_GROUP "<foundry-resource-group-name>"
```

**3. Effettua il provisioning di Foundry (account, progetto, modello e connessione AKS), quindi distribuisci l'agente:**

```bash
azd provision
azd deploy
azd ai agent show --output json
```

Procedi quando il JSON contiene `instance_identity.principal_id`. Questa è l' **istanza dell'agente
identità** del Passaggio 2.

**4. Concedi all'agente l'accesso al modello.** L'estensione non assegna questo ruolo al posto tuo. Usa
l'entità **istanza dell'agente** e non l'identità di hosting o del carico di lavoro, e assegnale l'ambito dell'
account Foundry che ospita la distribuzione del modello:

```bash
az role assignment create \
  --assignee-object-id "<agent-instance-principal-id>" \
  --assignee-principal-type ServicePrincipal \
  --role "Cognitive Services OpenAI User" \
  --scope "<model-hosting-foundry-account-resource-id>"
```

**5. Verifica che sia pronto e interagisci con l'agente:**

```bash
azd ai agent doctor
azd ai agent invoke --new-session "Remember the test word ORCHID. Reply with a brief acknowledgment."
azd ai agent invoke "What test word did I ask you to remember?"
azd ai agent invoke "Where are you running?"
```

La seconda risposta dovrebbe includere `ORCHID`, a indicare che la sessione Foundry ha mantenuto la
conversazione. `azd ai agent doctor` non verifica le chiamate al modello, quindi la chiamata invoke è la vera prova.
L'applicazione delle assegnazioni di ruolo può richiedere alcuni minuti; se la prima chiamata restituisce un errore di
autorizzazione, attendi e riprova.

---

## 8. Passaggio 5: verifica e gestione

Usa i comandi **di sola lettura** per vedere come Foundry ha configurato l'agente. Foundry gestisce queste
risorse, quindi osservale senza modificarle.

I tre strumenti Kubernetes (`az aks get-credentials`, `kubelogin` e `kubectl`) devono usare tutti
lo **stesso file kubeconfig**. Questa lezione usa un file dedicato, così i comandi non possono modificare i contesti degli
altri cluster, e imposta `KUBECONFIG` in modo che tutti gli strumenti lo trovino. Una variabile d'ambiente
rimane impostata solo per la shell corrente, quindi esegui tutti questi comandi nella stessa sessione.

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

Nell'elenco degli spazi dei nomi, cerca `foundry-system` e lo spazio dei nomi del progetto. Il
`foundry-router` servizio dovrebbe avere un IP del bilanciatore del carico (non `<pending>`) e il relativo pod dovrebbe essere
in `Ready`. La `.azure/` cartella è esclusa da git, quindi il file kubeconfig non finirà mai in un commit.

Leggi i log dell'agente tramite Foundry, usando l'ID sessione stampato da `invoke`:

```bash
azd ai agent monitor --session-id "<session-id>" --type system --tail 100
azd ai agent monitor --session-id "<session-id>" --type console --tail 100
```

Su AKS, l'osservabilità ha due livelli. Foundry registra **le tracce delle chiamate lato servizio** nella risorsa
Application Insights connessa al progetto. **Sei** responsabile dello stato dei nodi,
di Kubernetes, della rete, del registro e dello spazio di archiviazione, nonché di qualsiasi collector OpenTelemetry in esecuzione.

**Risoluzione dei problemi**

| Sintomo | Verifica |
|---|---|
| `azd provision` o l'installazione dell'estensione va in timeout | Le regole in uscita per l'estensione AKS e gli endpoint di Microsoft Container Registry |
| `azd provision` non riesce a causa di un errore di autorizzazione | Serve il ruolo Owner oppure Contributor più Role Based Access Control Administrator. In caso contrario, chiedi a un amministratore di [preparare manualmente le risorse](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources) |
| La chiamata invoke non riesce per un errore di autorizzazione del modello | Il ruolo è assegnato all'entità **istanza dell'agente** ed è applicato all'account che **ospita il modello**; attendi che le modifiche vengano applicate |
| Non è ancora `instance_identity.principal_id` disponibile | La distribuzione non è terminata. Attendi, poi esegui di nuovo `azd ai agent show --output json` e `azd ai agent doctor` |
| Foundry non riesce a raggiungere il cluster | `foundry-router` ha un IP del bilanciatore del carico, la regola in ingresso corrisponde a tale IP e l'area non è nell'elenco dei problemi noti |
| L'impostazione AKS non viene riconosciuta da `azd` | Hai impostato `AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true` nella **shell** e la tua `microsoft.foundry` estensione supporta BYO AKS (l'esempio ufficiale segnala che il pacchetto standard potrebbe non includere ancora una funzionalità di anteprima) |
| `kubectl` mostra il cluster sbagliato o chiede di accedere | `KUBECONFIG` punta al file della lezione **in questa shell**. Esegui `kubectl config current-context`, quindi esegui di nuovo `kubelogin convert-kubeconfig -l azurecli` ancora |

Consulta la
[guida ufficiale alla risoluzione dei problemi](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
per diagnosi più approfondite.

Per i controlli di valutazione delle pull request, i test di base e la promozione graduale delle versioni degli agenti, consulta
[Lezione 13: CI/CD per gli agenti](../lesson-13-agent-cicd/README.md).

Per i controlli di valutazione delle pull request, i test di base e la promozione graduale delle versioni degli agenti, consulta
[Lezione 13: CI/CD per gli agenti](../lesson-13-agent-cicd/README.md).

---

## 9. Pulizia

I nodi AKS, il registro, lo spazio di archiviazione e la distribuzione del modello continuano a generare costi finché non li elimini
Quando hai finito, segui la procedura approvata dalla tua organizzazione, ad esempio eliminando il
gruppo di risorse che contiene le risorse Foundry:

```bash
az group delete --name <foundry-resource-group-name> --yes --no-wait
```

Elimina separatamente il cluster AKS se lo hai creato per questa lezione e rimuovi il file locale
kubeconfig, così non restano credenziali del cluster. Non eliminare risorse che non ti appartengono.

```powershell
Remove-Item .azure/lesson-kubeconfig -ErrorAction SilentlyContinue
Remove-Item Env:KUBECONFIG -ErrorAction SilentlyContinue
```

```bash
rm -f .azure/lesson-kubeconfig
unset KUBECONFIG
```

---

## Verifica le parti offline

Dalla directory principale del repository:

```bash
python -m unittest -v tests.test_aks_hosting
```

I test verificano ogni requisito preliminare (e che ognuno possa causare un errore), sia le proprietà di Azure CLI sia quelle di ARM REST, che il report non stampi mai gli ID delle risorse e gli invarianti del manifest
collega AKS, distribuisce un contenitore, senza
(, e che l'agente si avvii e risponda `codeConfiguration`)in-process. CI esegue anche
`/readiness` sul manifest. `azd ai agent doctor --local-only` Esercitazioni pratiche

---

## Individua l'errore

1. **Salva l'output di.** per un cluster di test ed esegui il controllo preliminare. `az aks show` Correggi ogni controllo non superato oppure spiega perché non puoi modificare un cluster esistente.
   Scegli un ambiente di hosting
2. **Per.** a (una demo di un hackathon,) b (una banca le cui regole richiedono che tutta la capacità di calcolo sia all'interno) del cluster Kubernetes della propria sottoscrizione, e
   c (un team senza esperienza di Kubernetes, scegli tra) hosting gestito da Foundry e un cluster AKS autonomo e motiva la scelta.
   Esamina il manifest
3. **In.** , individua la riga che determina dove viene eseguito l'agente. Che `azure.yaml`cosa
   succede allo stesso `azure.yaml` se la elimini?
4. **Mappa le identità.** Per ciascun passaggio (recupero dell'immagine, snapshot della sessione, chiamata al modello, installazione dell'estensione
   Foundry), indica quale identità lo esegue.
5. **Converti un agente della Lezione 4.** Che cosa devi modificare nel `azure.yaml` della Lezione 4 per distribuire
   il relativo agente su AKS e quali funzionalità della Lezione 4 perderesti?

---

## Risorse

- [Agente ospitato sul tuo cluster AKS (anteprima)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks)
- [Guida introduttiva: distribuzione di un agente ospitato su AKS (anteprima)](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-hosted-agent-own-aks)
- [Prerequisiti e requisiti di AKS (anteprima)](https://learn.microsoft.com/azure/foundry/agents/how-to/hosted-agent-own-aks-prerequisites)
- [Architettura e risorse (anteprima)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
- [Disponibilità e limitazioni delle funzionalità (anteprima)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
- [Configurare le regole di rete e firewall per BYO-AKS (anteprima)](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
- [Preparare manualmente le risorse per gli agenti ospitati sul proprio cluster AKS](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources)
- [Risolvere i problemi degli agenti ospitati sul proprio cluster AKS](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
- [Esempio ufficiale: foundry-hosted-agents-on-your-aks](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks)
- [Agenti ospitati in Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [Documentazione di Azure Kubernetes Service](https://learn.microsoft.com/azure/aks/)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Disclaimer**:
Questo documento è stato tradotto utilizzando il servizio di traduzione AI [Co-op Translator](https://github.com/Azure/co-op-translator). Sebbene ci impegniamo per garantire la precisione, si prega di notare che le traduzioni automatizzate possono contenere errori o imprecisioni. Il documento originale nella sua lingua nativa deve essere considerato la fonte autorevole. Per informazioni critiche, si raccomanda una traduzione professionale effettuata da un essere umano. Non siamo responsabili per eventuali malintesi o interpretazioni errate derivanti dall’uso di questa traduzione.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->